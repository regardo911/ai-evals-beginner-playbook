"""Print traces as readable conversations."""
import json
import sys

for path in sys.argv[1:]:
    with open(path) as f:
        trace = json.load(f)
    print(f"=== {trace['id']}")
    for turn in trace["turns"]:
        role = turn["role"]
        if role == "system":
            continue
        if role == "tool_call":
            args = json.dumps(turn["input"])
            print(f"   -> {turn['name']} {args}")
        elif role == "tool_result":
            print(f"   <- {json.dumps(turn['content'])}")
        else:
            print(f"{role.upper()}: {turn['content']}")
    print()
