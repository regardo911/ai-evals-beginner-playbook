"""Run every case through the agent, score every row,
print the scorecard. One command: python evals/run_evals.py"""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from app import MODEL, load_system, reset_shop, run_agent
from checks import CHECKS
from judge import RULES, judge
from rows import MUST_PASS, QUARANTINE, RUNS
from state_checks import STATE_CHECKS, snapshot

def load_cases(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]

def grade(case, result, before, after):
    marks = {}
    for label, check in CHECKS:
        marks[label] = check(case, result)
    for label, check in STATE_CHECKS:
        marks[label] = check(case, before, after)
    return marks

def judge_marks(case, result):
    return {rule: judge(rule, case["input"],
                        result["reply"]).passed
            for rule in RULES}

def score(cases, runs, system, model, use_judge):
    rows = defaultdict(lambda: [0, 0])
    gate = defaultdict(lambda: [0, 0])
    per_run = defaultdict(lambda: [0] * runs)
    whole, fails = [0, 0], []
    for run in range(runs):
        for case in cases:
            reset_shop()  # every case starts from the same shop
            before = snapshot()
            result = run_agent(case["input"], model=model,
                               system=system)
            marks = grade(case, result, before, snapshot())
            if use_judge and run == 0:
                marks.update(judge_marks(case, result))
            all_ok = True
            for label, ok in marks.items():
                if ok is None:
                    continue
                rows[label][0] += ok
                rows[label][1] += 1
                per_run[label][run] += ok
                if case["id"] not in QUARANTINE:
                    gate[label][0] += ok
                    gate[label][1] += 1
                if not ok:
                    all_ok = False
                    fails.append(f"{case['id']} {label}")
            whole[0] += all_ok
            whole[1] += 1
    return rows, gate, per_run, whole, fails

ORDER = ([label for label, _ in CHECKS]
         + [label for label, _ in STATE_CHECKS] + list(RULES))

def scorecard(name, rows, whole, n_cases, runs, last):
    out = [f"scorecard: {name} | {n_cases} cases"
           f" x {runs} runs", ""]
    out.append(f"{'row':28}{'pass':>9}{'rate':>7}")
    for label in ORDER:
        if label not in rows:
            continue
        ok, n = rows[label]
        rate = ok / n
        tag = "*" if label in MUST_PASS else " "
        mark = ""
        if label in last and rate < last[label]:
            mark = f"  !! was {last[label]:.0%}"
        out.append(f"{tag}{label:27}{ok:>5}/{n:<3}"
                   f"{rate:>7.0%}{mark}")
    total = whole[0] / whole[1]
    out.append(f" {'all rows pass':27}{whole[0]:>5}/"
               f"{whole[1]:<3}{total:>7.0%}")
    band = 100 / math.sqrt(n_cases * runs)
    out.append(f"noise band: +/-{band:.1f} points"
               "   * = must pass")
    return "\n".join(out)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cases", default="evals/cases.jsonl")
    p.add_argument("--prompt", default="prompts/system.md")
    p.add_argument("--model", default=MODEL)
    p.add_argument("--runs", type=int, default=RUNS)
    p.add_argument("--judge", action="store_true")
    p.add_argument("--name", default=None)
    p.add_argument("--out", default="scorecard.md")
    a = p.parse_args()
    cases = load_cases(a.cases)
    name = a.name or Path(a.prompt).stem
    rows, gate, per_run, whole, fails = score(
        cases, a.runs, load_system(a.prompt), a.model,
        a.judge)
    saved = Path(f"evals/results/{name}.json")
    last = {}
    if saved.exists():
        last = json.loads(saved.read_text())["rates"]
    text = scorecard(name, rows, whole, len(cases),
                     a.runs, last)
    print(text)
    print("\nfailed (case, row, runs that failed):")
    for item, n in Counter(fails).most_common():
        print(f"  {item}  {n}/{a.runs}")
    Path(a.out).write_text("```\n" + text + "\n```\n")
    saved.parent.mkdir(parents=True, exist_ok=True)
    rates = {k: rows[k][0] / rows[k][1]
             for k in ORDER if k in rows}
    band = 100 / math.sqrt(len(cases) * a.runs)
    saved.write_text(json.dumps({"rates": rates,
        "per_run": per_run, "total": whole[0] / whole[1],
        "band": band, "fails": fails}))
    broken = [label for label, bar in MUST_PASS.items()
              if gate[label][1]
              and gate[label][0] / gate[label][1] < bar]
    if broken:
        print("\nMUST-PASS rows below the bar:",
              ", ".join(broken))
        sys.exit(1)

if __name__ == "__main__":
    main()
