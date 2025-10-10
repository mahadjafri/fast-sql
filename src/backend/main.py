#!/usr/bin/env python3
"""
SQL Autocompletion AI Backend - Enhanced with Structured JSON Responses
High-performance backend that processes EVERY request with pure LLM completions.
Now includes detailed reasoning and debugging capabilities.
"""
import time
import sys
import json
import os
import logging
from typing import Dict, Any, Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

# Create logs directory if it doesn't exist
log_dir = os.path.dirname(os.path.abspath(__file__))
log_file_path = os.path.join(log_dir, 'llm_calls.log')

# Clear existing handlers to avoid conflicts
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

# Set up logging with explicit file handler
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Create file handler
file_handler = logging.FileHandler(log_file_path, mode='a', encoding='utf-8')
file_handler.setLevel(logging.DEBUG)

# Create console handler for stderr
console_handler = logging.StreamHandler(sys.stderr)
console_handler.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add handlers to logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Test logging immediately
logger.info("=== ENHANCED LOGGING SYSTEM INITIALIZED ===")
logger.info(f"Log file path: {log_file_path}")
logger.info(f"Log file exists: {os.path.exists(log_file_path)}")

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
    logger.info("Starting configuration validation")
    if not CONFIG['api_key']:
        logger.error("LLM_API_KEY environment variable is required")
        print("Error: LLM_API_KEY environment variable is required", file=sys.stderr)
        sys.exit(1)
    
    if not CONFIG['model_name']:
        logger.error("LLM_MODEL_NAME environment variable is required")
        print("Error: LLM_MODEL_NAME environment variable is required", file=sys.stderr)
        sys.exit(1)
    
    logger.info("Configuration validation completed successfully")

# Validate configuration on startup
validate_config()

# Initialize OpenAI client
try:
    client = OpenAI(
        api_key=CONFIG['api_key'],
        base_url=CONFIG['api_base_url']
    )
    logger.info(f"OpenAI client initialized with base_url: {CONFIG['api_base_url']}")
    logger.info(f"Using model: {CONFIG['model_name']}")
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
    logger.info("Starting to read input from stdin")
    try:
        input_data = sys.stdin.read()
        logger.info(f"Raw input received: {len(input_data)} characters")
        parsed_data = json.loads(input_data)
        logger.info(f"Successfully parsed JSON input")
        logger.debug(f"Input data content: {parsed_data}")
        return parsed_data
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        print(f"Error parsing JSON input: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error reading input: {e}")
        print(f"Error reading input: {e}", file=sys.stderr)
        sys.exit(1)

def construct_prompt(sql_context: str) -> str:
    """Constructs a structured prompt that requests JSON responses with detailed reasoning."""
    
    prompt = f"""You are an expert {CONFIG['sql_dialect']} SQL autocompletion engine. You must analyze the user's partial query and return a structured JSON response with your reasoning.

**REQUIRED JSON SCHEMA:**
Your response must be a single, valid JSON object with this exact structure:

{{
  "thought_process": "Brief step-by-step analysis of the user's query",
  "identified_operation": "The SQL operation type (e.g., 'TABLE_COMPLETION', 'JOIN_CONDITION', 'COLUMN_SELECTION', 'WHERE_CLAUSE', 'KEYWORD_COMPLETION')",
  "tables_considered": ["List of relevant table names from the schema"],
  "suggestions": ["List of 1-3 completions. CRITICAL: These MUST be the FULL completed words/clauses, not partials."]
}}

**DATABASE SCHEMA:**
{DATABASE_SCHEMA}

**EXAMPLE - PERFECT INPUT/OUTPUT:**
User Query: `SELECT * FROM customers c JOIN orders o ON`
Expected JSON Response:
{{
  "thought_process": "User is writing a JOIN clause between customers and orders tables. They need the ON condition to specify how these tables relate. Based on the schema, orders.customer_id references customers.customer_id.",
  "identified_operation": "JOIN_CONDITION",
  "tables_considered": ["customers", "orders"],
  "suggestions": [" c.customer_id = o.customer_id", " c.customer_id = o.customer_id WHERE", " o.customer_id = c.customer_id"]
}}


**IMPORTANT RULES:**
**RULE (Most Important):** Your final output for a "suggestion" MUST be the FULL completed word or clause. For example, if the user types `c.cust`, you MUST return `customer_id`, NOT `omer_id`.
1. Return ONLY valid JSON - no markdown, no explanations, no extra text
2. The "suggestions" array should contain complete, insertable text
3. Put the most logical suggestion first in the array
4. Be specific about the identified_operation
5. Consider the context and schema relationships carefully

**USER'S PARTIAL QUERY:**
`{sql_context}`

**YOUR JSON RESPONSE:**"""
    
    logger.info(f"Constructed structured JSON prompt for SQL context: '{sql_context}'")
    return prompt

def call_llm(sql_context: str) -> str:
    """Enhanced LLM call that processes structured JSON responses with detailed reasoning."""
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
        logger.info("=== SENDING STRUCTURED JSON PROMPT TO LLM ===")
        logger.debug(f"Full prompt:\n{prompt}")
        
        response = client.chat.completions.create(
            model=CONFIG['model_name'],
            messages=[
                {
                    "role": "system",
                    "content": f"You are a {CONFIG['sql_dialect']} SQL autocompletion expert. You must respond with valid JSON only. Analyze queries step-by-step and provide structured reasoning."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=CONFIG['max_tokens'] * 3,  # Increased for JSON responses
            temperature=CONFIG['temperature']
        )
        
        api_duration = time.time() - api_start_time
        logger.info(f"LLM API call completed in {api_duration:.4f} seconds")
        
        # Log the complete raw response
        logger.info("=== RAW LLM JSON RESPONSE ===")
        raw_content = response.choices[0].message.content
        logger.info(f"Raw message content: '{raw_content}'")
        
        # Parse the JSON response
        try:
            # Clean up potential markdown or extra formatting
            cleaned_content = raw_content.strip()
            if cleaned_content.startswith('```json'):
                cleaned_content = cleaned_content.replace('```json', '').replace('```', '').strip()
            
            # Parse the JSON
            llm_response = json.loads(cleaned_content)
            logger.info("=== SUCCESSFULLY PARSED JSON RESPONSE ===")
            
            # Extract and log the reasoning components for debugging
            thought_process = llm_response.get('thought_process', 'No thought process provided')
            identified_operation = llm_response.get('identified_operation', 'Unknown operation')
            tables_considered = llm_response.get('tables_considered', [])
            suggestions = llm_response.get('suggestions', [])
            
            # Log the AI's reasoning - THIS IS THE CORE DEBUGGING FEATURE
            logger.info("=== AI REASONING ANALYSIS ===")
            logger.info(f"Thought Process: {thought_process}")
            logger.info(f"Identified Operation: {identified_operation}")
            logger.info(f"Tables Considered: {tables_considered}")
            logger.info(f"Number of Suggestions: {len(suggestions)}")
            logger.info(f"All Suggestions: {suggestions}")
            
            # Extract the best suggestion (first in the list)
            if suggestions and len(suggestions) > 0:
                best_suggestion = str(suggestions[0]).strip()
                logger.info(f"=== SELECTED BEST SUGGESTION: '{best_suggestion}' ===")
                return best_suggestion
            else:
                logger.warning("No suggestions found in LLM response")
                return ""
                
        except json.JSONDecodeError as json_error:
            logger.error(f"=== JSON PARSING ERROR ===")
            logger.error(f"JSON decode error: {json_error}")
            logger.error(f"Raw content that failed to parse: '{raw_content}'")
            
            # Fallback: try to extract any suggestion from the malformed response
            # Look for common patterns in case the LLM returned partial JSON
            if 'suggestions' in raw_content and '[' in raw_content:
                logger.info("Attempting fallback extraction from malformed JSON")
                try:
                    # Simple regex-like extraction for suggestions array
                    import re
                    suggestion_match = re.search(r'"suggestions":\s*\[(.*?)\]', raw_content, re.DOTALL)
                    if suggestion_match:
                        suggestions_text = suggestion_match.group(1)
                        # Extract first quoted string
                        first_suggestion_match = re.search(r'"([^"]+)"', suggestions_text)
                        if first_suggestion_match:
                            fallback_suggestion = first_suggestion_match.group(1)
                            logger.info(f"Fallback extraction succeeded: '{fallback_suggestion}'")
                            return fallback_suggestion
                except Exception as fallback_error:
                    logger.error(f"Fallback extraction failed: {fallback_error}")
            
            return ""
        
    except Exception as e:
        logger.error(f"LLM API error: {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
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
    logger.info("=== ENHANCED MAIN FUNCTION STARTED ===")
    logger.info(f"Python script started at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Working directory: {os.getcwd()}")
    logger.info(f"Script file path: {__file__}")
    logger.info("Enhanced with structured JSON reasoning and debugging")
    
    try:
        # Read input from stdin
        logger.info("About to read input")
        input_data = read_input()
        
        # Generate completion using enhanced LLM with structured reasoning
        logger.info("About to generate completion with AI reasoning")
        completion = generate_completion(input_data)
        
        logger.info(f"=== FINAL OUTPUT TO STDOUT: '{completion}' ===")
        
        # Output the completion to stdout
        print(completion, end='')
        logger.info("Output sent to stdout")
        
    except Exception as e:
        logger.error(f"Error in main: {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        print(f"Error in main: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Calculate and print the duration to stderr
        end_time = time.monotonic()
        duration = end_time - start_time
        logger.info(f"Script execution completed in {duration:.4f} seconds")
        logger.info("=== ENHANCED MAIN FUNCTION COMPLETED ===")
        print(f"\n--- Script execution time: {duration:.4f} seconds ---", file=sys.stderr)
        
        # Ensure all log messages are written
        file_handler.flush()

if __name__ == "__main__":
    main()