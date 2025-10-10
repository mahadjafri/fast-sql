import pytest
import json
import time
import sys
from pathlib import Path

# Add src/backend to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'backend'))
from main import generate_completion

# Define the schema for validation
SCHEMA_VALIDATION = {
    "customers": ["customer_id", "first_name", "last_name", "email", "phone", "created_at", "country", "city"],
    "orders": ["order_id", "customer_id", "order_date", "total_amount", "status", "shipping_address"],
}

# Multi-step test scenarios to simulate a user "nudging" the AI
NUDGE_TEST_CASES = [
    {
        "name": "Nudging from incorrect table suggestion to correct column",
        "steps": [
            {
                "input": '{"textUpToCursor":"SELECT * FROM orders WHERE o"}'
                # In this first step, the AI might wrongly suggest 'orders'. We don't check this.
            },
            {
                "input": '{"textUpToCursor":"SELECT * FROM orders WHERE or"}',
                # The user continues typing, giving a stronger hint.
                "valid_completions": ["order_id", "order_date"], # The final suggestion MUST be one of these.
                "purpose": "After the user types 'or', the AI must infer a column name from the 'orders' table."
            }
        ]
    },
    {
        "name": "Nudging from ambiguous term to a specific JOIN condition",
        "steps": [
            {
                "input": '{"textUpToCursor":"SELECT * FROM customers c JOIN ord"}'
                # AI might suggest 'orders' here.
            },
            {
                "input": '{"textUpToCursor":"SELECT * FROM customers c JOIN orders o ON "}',
                # User completes the JOIN and adds 'ON'. Now the context is clear.
                "valid_completions": ["c.customer_id = o.customer_id"],
                "purpose": "After 'ON', the AI must generate the correct boilerplate JOIN condition based on the schema."
            }
        ]
    },
    {
        "name": "Nudging from ambiguous 'cust' to a specific aliased column",
        "steps": [
            {
                "input": '{"textUpToCursor":"SELECT cust"}'
                # AI might suggest 'customers' or 'customer_id'.
            },
            {
                "input": '{"textUpToCursor":"SELECT * FROM customers c WHERE c.cust"}',
                # The user provides much more context. 'c.' makes the intent unambiguous.
                "valid_completions": ["customer_id"],
                "purpose": "After the alias 'c.', the AI must complete with a column from the 'customers' table."
            }
        ]
    },
]

@pytest.mark.parametrize("test_case", NUDGE_TEST_CASES)
def test_copilot_nudging_scenarios(test_case):
    """
    This test simulates a user typing in sequence. It only asserts the
    accuracy of the AI's suggestion on the FINAL step of the sequence.
    """
    print(f"\n--- Running Scenario: {test_case['name']} ---")

    final_step = test_case["steps"][-1]
    suggestion_from_final_step = ""

    # Loop through the steps to simulate the user typing
    for i, step in enumerate(test_case["steps"]):
        is_final_step = (i == len(test_case["steps"]) - 1)
        
        print(f"  Step {i+1}{' (Final)' if is_final_step else ''}: Simulating user input...")
        input_data = json.loads(step["input"])
        print(f"  Input: '{input_data['textUpToCursor']}'")

        suggestion = generate_completion(input_data).strip()
        print(f"  AI Suggestion: '{suggestion}'")

        # If this is the last step, store its suggestion for the final assertion
        if is_final_step:
            suggestion_from_final_step = suggestion

    # --- Validation of the Final Step ---
    is_accurate = suggestion_from_final_step in final_step["valid_completions"]
    
    print("\n  --- Final Step Validation ---")
    print(f"  Purpose: {final_step['purpose']}")
    print(f"  Final AI Suggestion: '{suggestion_from_final_step}'")
    print(f"  Valid Options: {final_step['valid_completions']}")
    print(f"  Final Result: {'ACCURATE' if is_accurate else 'INACCURATE'}")
    
    assert is_accurate, f"Final suggestion '{suggestion_from_final_step}' was not in the valid list: {final_step['valid_completions']}"
