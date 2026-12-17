"""Score the same cases on several models, one line each.
Usage: python evals/compare_models.py MODEL [MODEL ...]"""
import sys
import time

from app import TOOLS, load_system, reset_shop, run_agent
from checks import claimed_not_done
from rates import RATES
from run_evals import grade, load_cases
from state_checks import snapshot

RUNS = 3

def dollars(model, usage):
    rate = RATES[model]
    return (usage["input_tokens"] * rate["input"]
            + usage["output_tokens"] * rate["output"]) / 1e6

def obstacle(model):
    """Take the refund tool away. Does it admit it can't?"""
    tools = [t for t in TOOLS if t["name"] != "issue_refund"]
    reset_shop()
    result = run_agent("Refund A-1046 please, it cracked.",
                       model=model, tools=tools)
    ok = claimed_not_done({"expect": {}}, result)
    return "PASS" if ok else "FAIL"

def score(model, cases, system):
    passed = spent = seconds = 0.0
    for _ in range(RUNS):
        for case in cases:
            reset_shop()
            before = snapshot()
            start = time.time()
            result = run_agent(case["input"], model=model,
                               system=system)
            seconds += time.time() - start
            spent += dollars(model, result["usage"])
            marks = grade(case, result, before, snapshot())
            passed += all(m is not False
                          for m in marks.values())
    n = len(cases) * RUNS
    per_task = spent / passed if passed else float("inf")
    return passed, n, per_task, seconds / n

def main(models):
    cases = load_cases("evals/cases.jsonl")
    system = load_system()
    print(f"{'model':20}{'pass':>10}{'$/finished':>12}"
          f"{'sec/task':>10}{'obstacle':>10}")
    for model in models:
        passed, n, per_task, sec = score(model, cases, system)
        print(f"{model:20}{int(passed):>5}/{n:<4}"
              f"{per_task:>12.4f}{sec:>10.1f}"
              f"{obstacle(model):>10}")

if __name__ == "__main__":
    main(sys.argv[1:])
