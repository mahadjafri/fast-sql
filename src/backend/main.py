#!/usr/bin/env python3
"""
SQL Autocompletion AI Backend - Enhanced with Structured JSON Responses
Persistent process mode: reads NDJSON requests from stdin, writes NDJSON responses to stdout.
"""
import time
import sys
import json
import os
import re
import traceback
import logging
from typing import Dict, Any, Optional, List
from openai import OpenAI
from dotenv import load_dotenv
from create_prompts import construct_prompt
from utils import parse_table_bindings, detect_unresolved_alias_prefix

load_dotenv(override=True)

# Set up logging to file + stderr
log_dir = os.path.dirname(os.path.abspath(__file__))
log_file_path = os.path.join(log_dir, 'llm_calls.log')

for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler(log_file_path, mode='a', encoding='utf-8')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))

console_handler = logging.StreamHandler(sys.stderr)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))

logger.addHandler(file_handler)
logger.addHandler(console_handler)

logger.info("=== SQL AI BACKEND STARTED (persistent NDJSON mode) ===")

# Configuration
CONFIG = {
    'api_key': os.getenv('LLM_API_KEY', ''),
    'api_base_url': os.getenv('LLM_API_BASE_URL', 'https://api.groq.com/openai/v1'),
    'model_name': os.getenv('LLM_MODEL_NAME', 'llama3-8b-8192'),
    'sql_dialect': os.getenv('SQL_DIALECT', 'Trino'),
    'max_tokens': int(os.getenv('LLM_MAX_TOKENS', '100')),  # Increased from 50 to avoid JSON truncation
    'temperature': float(os.getenv('LLM_TEMPERATURE', '0.1')),
}


def validate_config() -> None:
    if not CONFIG['api_key']:
        logger.error("LLM_API_KEY environment variable is required")
        sys.exit(1)
    if not CONFIG['model_name']:
        logger.error("LLM_MODEL_NAME environment variable is required")
        sys.exit(1)
    logger.info("Configuration validated successfully")


validate_config()

try:
    client = OpenAI(api_key=CONFIG['api_key'], base_url=CONFIG['api_base_url'])
    logger.info(f"OpenAI client initialized: {CONFIG['api_base_url']} / {CONFIG['model_name']}")
except Exception as e:
    logger.error(f"Error initializing OpenAI client: {e}")
    sys.exit(1)

# Database schema
DATABASE_SCHEMA = """
Tables:
- customers (customer_id, first_name, last_name, email, phone, created_at, country, city)
- orders (order_id, customer_id→customers, order_date, total_amount, status, shipping_address)
- products (product_id, product_name, category, price, stock_quantity, supplier)
- order_items (order_item_id, order_id→orders, product_id→products, quantity, unit_price)
"""

# Parsed schema for validation — used to reject hallucinated column/table names
SCHEMA_COLUMNS: Dict[str, List[str]] = {
    "customers": ["customer_id", "first_name", "last_name", "email", "phone", "created_at", "country", "city"],
    "orders": ["order_id", "customer_id", "order_date", "total_amount", "status", "shipping_address"],
    "products": ["product_id", "product_name", "category", "price", "stock_quantity", "supplier"],
    "order_items": ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
}
ALL_TABLES = set(SCHEMA_COLUMNS.keys())
ALL_COLUMNS = {col for cols in SCHEMA_COLUMNS.values() for col in cols}


def _suggestion_is_valid(suggestion: str) -> bool:
    """
    Returns True if the suggestion doesn't contain identifiers that aren't in the schema.
    Allows SQL keywords, operators, wildcards, and known schema identifiers.
    """
    # Strip alias qualifiers (e.g. "c.customer_id" → "customer_id")
    identifiers = re.findall(r'[A-Za-z_]\w*', suggestion)
    sql_keywords = {
        'select', 'from', 'where', 'join', 'on', 'and', 'or', 'not', 'in', 'is', 'null',
        'as', 'by', 'group', 'order', 'having', 'limit', 'distinct', 'case', 'when',
        'then', 'else', 'end', 'inner', 'left', 'right', 'outer', 'full', 'cross',
        'union', 'all', 'exists', 'between', 'like', 'asc', 'desc', 'avg', 'sum',
        'count', 'min', 'max', 'coalesce', 'cast', 'over', 'partition',
    }
    for ident in identifiers:
        lower = ident.lower()
        if lower in sql_keywords:
            continue
        if lower in ALL_TABLES or lower in ALL_COLUMNS:
            continue
        # Single-letter identifiers are likely aliases — allow them
        if len(ident) == 1:
            continue
        # Unknown identifier: likely a hallucination
        logger.warning(f"Schema validation: unknown identifier '{ident}' in suggestion '{suggestion}'")
        return False
    return True


def call_llm(sql_context: str) -> str:
    """Calls the LLM with a structured JSON prompt and returns the best suggestion."""
    if not sql_context or len(sql_context.strip()) < 2:
        return ""
    if len(sql_context) > 1000:
        return ""

    api_start = time.time()

    try:
        # Pre-parse SQL context using utilities for better accuracy
        bindings = parse_table_bindings(sql_context)
        unresolved = detect_unresolved_alias_prefix(sql_context)

        prompt = construct_prompt(sql_context, CONFIG, DATABASE_SCHEMA, bindings, unresolved)
        logger.debug(f"Prompt:\n{prompt}")

        response = client.chat.completions.create(
            model=CONFIG['model_name'],
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"You are a {CONFIG['sql_dialect']} SQL autocompletion engine. "
                        "Return exactly one valid JSON object. No markdown, no prose."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=CONFIG['max_tokens'] * 3,
            temperature=CONFIG['temperature']
        )

        logger.info(f"LLM call completed in {time.time() - api_start:.3f}s")
        raw_content = response.choices[0].message.content
        logger.debug(f"Raw response: {raw_content}")

        # Parse JSON response
        try:
            cleaned = raw_content.strip()
            if cleaned.startswith('```'):
                cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
                cleaned = re.sub(r'\s*```$', '', cleaned)
            llm_response = json.loads(cleaned)
        except json.JSONDecodeError:
            logger.error(f"JSON parse failed. Attempting fallback extraction. Raw: {raw_content!r}")
            # Fallback: regex-extract suggestions array
            match = re.search(r'"suggestions":\s*\[(.*?)\]', raw_content, re.DOTALL)
            if match:
                first = re.search(r'"([^"]+)"', match.group(1))
                if first:
                    logger.info(f"Fallback extraction: {first.group(1)!r}")
                    return first.group(1)
            return ""

        suggestions: List[str] = llm_response.get('suggestions', [])
        logger.info(f"Suggestions: {suggestions} | Op: {llm_response.get('identified_operation')} | Thought: {llm_response.get('thought_process')}")

        # Return first suggestion that passes schema validation
        for suggestion in suggestions:
            s = str(suggestion).strip()
            if s and _suggestion_is_valid(s):
                logger.info(f"Selected suggestion: {s!r}")
                return s

        logger.warning("No schema-valid suggestion found in LLM response")
        return ""

    except Exception as e:
        logger.error(f"LLM error: {e}\n{traceback.format_exc()}")
        return ""


def generate_completion(input_data: Dict[str, Any]) -> str:
    """Generates a completion for the given input."""
    text_up_to_cursor = input_data.get('textUpToCursor', '')
    if not text_up_to_cursor:
        return ""
    result = call_llm(text_up_to_cursor)
    logger.info(f"Returning completion: {result!r}")
    return result


def main() -> None:
    """Persistent NDJSON loop: reads one request per line, writes one response per line."""
    logger.info("Entering NDJSON request loop")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            input_data = json.loads(line)
            request_id = input_data.get('requestId', '')
            suggestion = generate_completion(input_data)
            response_line = json.dumps({"requestId": request_id, "suggestion": suggestion})
            sys.stdout.write(response_line + "\n")
            sys.stdout.flush()
            file_handler.flush()
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse request line: {e} | Line: {line!r}")
            # Write an empty response so the client isn't left hanging if it has a requestId
            try:
                partial = json.loads(line)
                rid = partial.get('requestId', '')
                sys.stdout.write(json.dumps({"requestId": rid, "suggestion": ""}) + "\n")
                sys.stdout.flush()
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Unexpected error processing request: {e}\n{traceback.format_exc()}")

    logger.info("stdin closed — exiting.")


if __name__ == "__main__":
    main()
