import pytest
import json
import time
import sys
from pathlib import Path

# Add src/backend to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'backend'))
from main import generate_completion

# Define the schema as a data structure for easy validation
SCHEMA_VALIDATION = {
    "customers": ["customer_id", "first_name", "last_name", "email", "phone", "created_at", "country", "city"],
    "orders": ["order_id", "customer_id", "order_date", "total_amount", "status", "shipping_address"],
    "products": ["product_id", "product_name", "category", "price", "stock_quantity", "supplier"],
    "order_items": ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
}

# List of difficult test cases with expected valid completions
ACCURACY_TEST_CASES = [
    # 1. User's original problem: Suggesting a column in a WHERE clause
    {
        "name": "Column in WHERE clause",
        "input": '{"textUpToCursor":"SELECT * FROM orders WHERE o"}',
        "valid_completions": SCHEMA_VALIDATION["orders"] # Must be a column from 'orders'
    },
    # 2. Suggesting a column after an alias in a WHERE clause
    {
        "name": "Column in WHERE clause with alias",
        "input": '{"textUpToCursor":"SELECT * FROM customers c WHERE c."}',
        "valid_completions": SCHEMA_VALIDATION["customers"]
    },
    # 3. Suggesting a column in a SELECT statement
    {
        "name": "Column in SELECT clause",
        "input": '{"textUpToCursor":"SELECT custo"}',
        "valid_completions": ["customers", "customer_id"] # Could be the table or a column
    },
    # 4. Correct JOIN condition after multiple tables are mentioned
    {
        "name": "Complex JOIN condition",
        "input": '{"textUpToCursor":"SELECT c.first_name, o.order_date FROM customers c JOIN orders o ON "}',
        "valid_completions": ["c.customer_id = o.customer_id"] # Must be this specific join
    },
    # 5. Suggesting a table name after FROM (should not suggest a column)
    {
        "name": "Table name after FROM",
        "input": '{"textUpToCursor":"SELECT * FROM prod"}',
        "valid_completions": ["products"]
    },
    # 6. Suggesting a column within an aggregate function
    {
        "name": "Column in aggregate function",
        "input": '{"textUpToCursor":"SELECT AVG(pri"}',
        "valid_completions": ["price"] # Most likely column for AVG is price
    },
]

@pytest.mark.parametrize("test_case", ACCURACY_TEST_CASES)
def test_completion_accuracy_and_performance(test_case):
    """
    This test checks for both accuracy and speed.
    - Accuracy: Is the suggestion in the list of valid possibilities?
    - Speed: Was it generated within the time limit?
    """
    PERFORMANCE_THRESHOLD_SECONDS = 3.0
    
    input_data = json.loads(test_case["input"])
    
    start_time = time.monotonic()
    suggestion = generate_completion(input_data).strip()
    duration = time.monotonic() - start_time
    
    is_accurate = suggestion in test_case["valid_completions"]

    print(
        f"\n--- Test: {test_case['name']} ---\n"
        f"Input: {input_data['textUpToCursor']}\n"
        f"Suggestion: '{suggestion}'\n"
        f"Valid Options: {test_case['valid_completions']}\n"
        f"Time Taken: {duration:.4f} seconds\n"
        f"Result: {'ACCURATE' if is_accurate else 'INACCURATE'}"
    )
    
    assert is_accurate, f"Suggestion '{suggestion}' is not in the list of valid completions: {test_case['valid_completions']}"
    assert duration < PERFORMANCE_THRESHOLD_SECONDS, f"Completion took too long: {duration:.4f}s"
