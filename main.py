#!/usr/bin/env python3
"""
SQL Autocompletion AI Backend
High-performance backend that processes EVERY request with pure LLM completions.
No rule-based logic - everything comes from the AI.
"""
import time
import sys
import json
import os
import logging
from typing import Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

# Set up logging to file
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('llm_calls.log', mode='a', encoding='utf-8'),
        logging.StreamHandler(sys.stderr)  # Also log to stderr for debugging
    ]
)
logger = logging.getLogger(__name__)

# Configuration dictionary for easy management of settings
CONFIG = {
    # LLM API Configuration
    'api_key': os.getenv('LLM_API_KEY', ''),
    'api_base_url': os.getenv('LLM_API_BASE_URL', 'https://api.groq.com/openai/v1'),
    'model_name': os.getenv('LLM_MODEL_NAME', 'llama3-8b-8192'),
    
    # SQL Dialect Configuration
    'sql_dialect': os.getenv('SQL_DIALECT', 'Trino'),
    
    # LLM Parameters - Optimized for speed and accuracy
    'max_tokens': int(os.getenv('LLM_MAX_TOKENS', '50')),
    'temperature': float(os.getenv('LLM_TEMPERATURE', '0.1')),
}

def validate_config():
    """Validates that required configuration is present."""
    if not CONFIG['api_key']:
        logger.error("LLM_API_KEY environment variable is required")
        print("Error: LLM_API_KEY environment variable is required", file=sys.stderr)
        sys.exit(1)
    
    if not CONFIG['model_name']:
        logger.error("LLM_MODEL_NAME environment variable is required")
        print("Error: LLM_MODEL_NAME environment variable is required", file=sys.stderr)
        sys.exit(1)

# Validate configuration on startup
validate_config()
logger.info("Configuration validated successfully")

# Initialize OpenAI client
try:
    client = OpenAI(
        api_key=CONFIG['api_key'],
        base_url=CONFIG['api_base_url']
    )
    logger.info(f"OpenAI client initialized with base_url: {CONFIG['api_base_url']}")
except Exception as e:
    logger.error(f"Error initializing OpenAI client: {e}")
    print(f"Error initializing OpenAI client: {e}", file=sys.stderr)
    sys.exit(1)

# Database schema - optimized for fast parsing
DATABASE_SCHEMA = """
Tables:
- customers (customer_id, first_name, last_name, email, phone, created_at, country, city)
- orders (order_id, customer_id→customers, order_date, total_amount, status, shipping_address)  
- products (product_id, product_name, category, price, stock_quantity, supplier)
- order_items (order_item_id, order_id→orders, product_id→products, quantity, unit_price)
"""

def read_input() -> Dict[str, Any]:
    """Reads input data from stdin."""
    try:
        input_data = sys.stdin.read()
        parsed_data = json.loads(input_data)
        logger.info(f"Successfully read input data: {len(input_data)} characters")
        logger.debug(f"Input data content: {parsed_data}")
        return parsed_data
    except Exception as e:
        logger.error(f"Error reading input: {e}")
        print(f"Error reading input: {e}", file=sys.stderr)
        sys.exit(1)

def construct_prompt(sql_context: str) -> str:
    """Constructs an optimized prompt for fast, accurate SQL completions."""
    prompt = f"""Complete this {CONFIG['sql_dialect']} SQL query. Provide ONLY the next word(s) that should follow.

Schema: {DATABASE_SCHEMA}

Current query: {sql_context}

Rules:
- Complete partial table names (e.g., "ord" → "orders")
- Add JOIN conditions using foreign keys (e.g., after "JOIN customers" → " ON orders.customer_id = customers.customer_id")
- Suggest relevant columns for SELECT/WHERE
- Use {CONFIG['sql_dialect']} syntax
- Return empty if query is complete
- Maximum 3-4 words

Completion:"""
    
    logger.debug(f"Constructed prompt for SQL context: '{sql_context}'")
    return prompt

def call_llm(sql_context: str) -> str:
    """Pure LLM call - no rule-based logic."""
    logger.info(f"call_llm called with SQL context: '{sql_context}' (length: {len(sql_context)})")
    
    # Skip empty or very short inputs for performance
    if not sql_context or len(sql_context.strip()) < 2:
        logger.info("Skipping LLM call: SQL context too short")
        return ""
    
    # Skip very long inputs to avoid expensive calls
    if len(sql_context) > 1000:
        logger.info("Skipping LLM call: SQL context too long (>1000 chars)")
        return ""
    
    api_start_time = time.time()
    
    try:
        prompt = construct_prompt(sql_context)
        logger.info("=== SENDING PROMPT TO LLM ===")
        logger.info(f"Full prompt:\n{prompt}")
        
        response = client.chat.completions.create(
            model=CONFIG['model_name'],
            messages=[
                {
                    "role": "system",
                    "content": f"You are a {CONFIG['sql_dialect']} SQL completion expert. Complete partial queries with the most logical next words. Be fast and precise."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=CONFIG['max_tokens'],
            temperature=CONFIG['temperature'],
            stop=["\n", "Rules:", "Current query:", "Schema:", "Completion:"]
        )
        
        api_duration = time.time() - api_start_time
        logger.info(f"LLM API call completed in {api_duration:.4f} seconds")
        
        # Log the complete raw response
        logger.info("=== RAW LLM RESPONSE ===")
        logger.info(f"Complete response object: {response}")
        logger.info(f"Response choices: {response.choices}")
        logger.info(f"Raw message content: '{response.choices[0].message.content}'")
        
        completion = response.choices[0].message.content.strip()
        logger.info(f"After initial strip: '{completion}'")
        
        # Clean up completion
        completion = completion.replace('"', '').replace("'", '').strip()
        logger.info(f"After quote removal: '{completion}'")
        
        # Remove common prefixes that might appear
        prefixes_to_remove = ['completion:', 'answer:', 'result:', 'suggestion:']
        for prefix in prefixes_to_remove:
            if completion.lower().startswith(prefix):
                completion = completion[len(prefix):].strip()
                logger.info(f"Removed prefix '{prefix}', result: '{completion}'")
        
        logger.info(f"=== FINAL CLEANED COMPLETION: '{completion}' ===")
        return completion
        
    except Exception as e:
        logger.error(f"LLM API error: {e}")
        print(f"LLM API error: {e}", file=sys.stderr)
        return ""

def generate_completion(input_data: Dict[str, Any]) -> str:
    """
    Generates completion - NO FILTERING, processes every request.
    This is the core function that handles every single keystroke.
    """
    text_up_to_cursor = input_data.get('textUpToCursor', '')
    logger.info(f"generate_completion called with textUpToCursor: '{text_up_to_cursor}'")
    
    # The ONLY check we do is for completely empty input
    if not text_up_to_cursor:
        logger.info("Returning empty - no text up to cursor")
        return ""
    
    # Every other case goes straight to the LLM
    result = call_llm(text_up_to_cursor)
    logger.info(f"generate_completion returning: '{result}'")
    return result

def main():
    """Main entry point - processes every request from VS Code."""
    start_time = time.monotonic()
    logger.info("=== MAIN FUNCTION STARTED ===")
    
    try:
        # Read input from stdin
        input_data = read_input()
        
        # Generate completion using pure LLM
        completion = generate_completion(input_data)
        
        logger.info(f"=== FINAL OUTPUT TO STDOUT: '{completion}' ===")
        
        # Output the completion to stdout
        print(completion, end='')
        
    except Exception as e:
        logger.error(f"Error in main: {e}")
        print(f"Error in main: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Calculate and print the duration to stderr
        end_time = time.monotonic()
        duration = end_time - start_time
        logger.info(f"Script execution completed in {duration:.4f} seconds")
        print(f"\n--- Script execution time: {duration:.4f} seconds ---", file=sys.stderr)

if __name__ == "__main__":
    main()