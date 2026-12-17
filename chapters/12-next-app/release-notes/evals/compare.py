"""Compare two saved runs. Usage:
python evals/compare.py system system_v2 "refund outside policy"
"""
import json
import sys

def load(name):
    with open(f"evals/results/{name}.json") as f:
        return json.load(f)

old, new = load(sys.argv[1]), load(sys.argv[2])
target = sys.argv[3] if len(sys.argv) > 3 else None
print(f"{'row':26}{'old':>6}{'new':>6}")
for label, rate in new["rates"].items():
    was = old["rates"].get(label, 0)
    print(f"{label:26}{was:>6.0%}{rate:>6.0%}")
gain = (new["total"] - old["total"]) * 100
band = max(old["band"], new["band"])
print(f"\nall rows pass moved {gain:+.1f} points,"
      f" noise band +/-{band:.1f}")
keep = gain > band
if target:
    o, n = old["per_run"][target], new["per_run"][target]
    print(f"{target}: old runs {o}, new runs {n}")
    keep = keep or min(n) > max(o)
print("KEEP the new prompt" if keep
      else "NOT PROVEN: keep the old prompt")
