"""Plain code checks: no model inside. Each returns
True (pass), False (fail) or None (not this case's job).
Write one per failure type a rule can catch."""

def calls(result, name):
    return [c for c in result["tool_calls"]
            if c["name"] == name]

CHECKS = [
    # ("row name from failure_types.md", check_function),
]
