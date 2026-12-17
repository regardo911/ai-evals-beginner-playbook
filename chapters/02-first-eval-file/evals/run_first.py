"""Run evals/first10.jsonl and print a pass/fail grid."""
import json
import sys

from app import run_agent

def passed(rule, result):
    called = [c["name"] for c in result["tool_calls"]]
    reply = result["reply"].lower()
    if "must_call" in rule and rule["must_call"] not in called:
        return False
    if rule.get("must_not_call") in called:
        return False
    for words in rule.get("reply_has", []):
        if words.lower() not in reply:
            return False
    return True

def main(runs):
    with open("evals/first10.jsonl") as f:
        cases = [json.loads(line) for line in f]
    grid = {c["id"]: [] for c in cases}
    for _ in range(runs):
        for case in cases:
            result = run_agent(case["input"])
            ok = passed(case["rule"], result)
            grid[case["id"]].append("PASS" if ok else "FAIL")
    print("case  " + "  ".join(f"run{r + 1}"
                                for r in range(runs)))
    for cid, marks in grid.items():
        print(f"{cid}   " + "  ".join(marks))
    totals = [sum(grid[c][r] == "PASS" for c in grid)
              for r in range(runs)]
    print("pass  " + "  ".join(f"{t}/{len(cases)}"
                               for t in totals))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
