import pytest
import json
import time
import sys
from pathlib import Path

# Add src/backend to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'backend'))
from main import generate_completion

# --- Original Test Suite ---
BASIC_TEST_QUERIES = [
    ("Complete table name", '{"textUpToCursor":"SELECT * FROM cus"}'),
    ("Suggest columns after SELECT", '{"textUpToCursor":"SELECT customer_id, first_name FROM customers WHERE "}'),
    ("Suggest JOIN condition", '{"textUpToCursor":"SELECT * FROM orders o JOIN order_items oi ON "}'),
    ("Suggest WHERE clause", '{"textUpToCursor":"SELECT product_name, category FROM products WHERE ca"}'),
    ("Handle nested query", '{"textUpToCursor":"SELECT * FROM customers WHERE customer_id IN (SELECT cust"}'),
    ("Suggest GROUP BY clause", '{"textUpToCursor":"SELECT country, COUNT(customer_id) FROM customers GROUP BY "}'),
    ("Suggest ORDER BY clause", '{"textUpToCursor":"SELECT * FROM orders WHERE status = \'completed\' ORDER BY "}'),
]

# --- New, More Difficult Test Suite ---
ADVANCED_TEST_QUERIES = [
    ("Multiple JOINs", '{"textUpToCursor":"SELECT c.first_name, p.product_name, oi.quantity FROM customers c JOIN orders o ON c.customer_id = o.customer_id JOIN order_items oi ON o.order_id = oi.order_id JOIN products p ON "}' ),
    ("CTE Completion", '{"textUpToCursor":"WITH usa_customers AS (SELECT * FROM customers WHERE country = \'USA\') SELECT * FROM usa_customers WHERE "}' ),
    ("Subquery in WHERE", '{"textUpToCursor":"SELECT product_name FROM products WHERE product_id IN (SELECT product_id FROM order_items WHERE quantity > 10 AND order_id IN (SELECT "}' ),
    ("Aggregate with HAVING", '{"textUpToCursor":"SELECT c.first_name, c.last_name, COUNT(o.order_id) as order_count FROM customers c JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id HAVING "}' ),
    ("CASE statement", '{"textUpToCursor":"SELECT order_id, total_amount, CASE WHEN total_amount > 500 THEN \'High Value\' WHEN total_amount > 100 THEN \'Medium Value\' ELSE "}' ),
    ("Window function", '{"textUpToCursor":"SELECT product_name, category, price, RANK() OVER (PARTITION BY category ORDER BY "}' )
]

# Combine both test suites
ALL_TESTS = BASIC_TEST_QUERIES + ADVANCED_TEST_QUERIES

@pytest.mark.parametrize("test_name, input_json", ALL_TESTS)
def test_completion_performance(test_name, input_json):
    """
    This test runs various queries, measures the completion time,
    and asserts that it is within an acceptable threshold.
    """
    PERFORMANCE_THRESHOLD_SECONDS = 3.0 # Increased to 3.0s for more complex queries
    
    input_data = json.loads(input_json)
    start_time = time.monotonic()
    suggestion = generate_completion(input_data)
    end_time = time.monotonic()
    duration = end_time - start_time
    
    print(
        f"\n--- Test: {test_name} ---\n"
        f"Input: {input_data['textUpToCursor']}\n"
        f"Suggestion: {suggestion}\n"
        f"Time Taken: {duration:.4f} seconds"
    )
    
    assert duration < PERFORMANCE_THRESHOLD_SECONDS, f"Completion took too long: {duration:.4f}s"