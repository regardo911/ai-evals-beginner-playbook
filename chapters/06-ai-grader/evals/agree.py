"""How often does the judge agree with your labels?
python evals/agree.py tune      (or test, or all)
python evals/agree.py all --flips"""
import csv
import sys

from judge import judge

split = sys.argv[1] if len(sys.argv) > 1 else "tune"
flips_mode = "--flips" in sys.argv
with open("evals/labels.csv") as f:
    rows = [r for r in csv.DictReader(f)
            if split == "all" or r["split"] == split]
# book fix 1: stop before any judge call on ungraded rows (BOOK-FIXES.md)
ungraded = [r["id"] for r in rows
            if r["human"].strip().lower() not in ("pass", "fail")]
if ungraded:
    print(f"{len(ungraded)} row(s) have no pass or fail in the human"
          f" column: {', '.join(ungraded)}. Grade them first.")
    sys.exit(1)

agree = caught = fails = good_passed = goods = flips = 0
for r in rows:
    human = r["human"].strip().lower() == "pass"
    v = judge(r["rule"], r["customer"], r["reply"])
    if flips_mode:
        again = judge(r["rule"], r["customer"], r["reply"])
        if again.passed != v.passed:
            flips += 1
            print(f"FLIP   {r['id']} {r['rule']}")
    agree += v.passed == human
    if human:
        goods += 1
        good_passed += v.passed
    else:
        fails += 1
        caught += not v.passed
    if v.passed != human:
        kind = "MISSED" if v.passed else "FALSE ALARM"
        print(f"{kind:12} {r['id']} {r['rule']}: {v.reason}")

print(f"\n{split}: agrees on {agree} of {len(rows)}")
print(f"caught failures:     {caught} of {fails}")
print(f"passed good answers: {good_passed} of {goods}")
if flips_mode:
    print(f"flipped on a second run: {flips} of {len(rows)}")
