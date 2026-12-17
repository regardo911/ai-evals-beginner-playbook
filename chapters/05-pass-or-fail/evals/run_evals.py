"""Run every case through the agent, score every row,
print the scorecard. One command: python evals/run_evals.py"""
import argparse
import json
import math
from collections import Counter
from pathlib import Path

from app import MODEL, load_system, reset_shop, run_agent
from checks import CHECKS

def load_cases(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]

def score(cases, runs, system, model):
    rows = {label: [0, 0] for label, _ in CHECKS}
    per_run = {label: [0] * runs for label, _ in CHECKS}
    whole = [0, 0]
    fails = []
    for run in range(runs):
        for case in cases:
            reset_shop()  # every case starts from the same shop
            result = run_agent(case["input"], model=model,
                               system=system)
            all_ok = True
            for label, check in CHECKS:
                ok = check(case, result)
                if ok is None:
                    continue
                rows[label][0] += ok
                rows[label][1] += 1
                per_run[label][run] += ok
                if not ok:
                    all_ok = False
                    fails.append(f"{case['id']} {label}")
            whole[0] += all_ok
            whole[1] += 1
    return rows, per_run, whole, fails

def scorecard(name, rows, whole, n_cases, runs, last):
    out = [f"scorecard: {name} | {n_cases} cases"
           f" x {runs} runs", ""]
    out.append(f"{'row':26}{'pass':>9}{'rate':>7}")
    for label, (ok, n) in rows.items():
        if n == 0:
            continue
        rate = ok / n
        mark = ""
        if label in last and rate < last[label]:
            mark = f"  !! was {last[label]:.0%}"
        out.append(f"{label:26}{ok:>5}/{n:<3}{rate:>7.0%}"
                   + mark)
    total = whole[0] / whole[1]
    out.append(f"{'all rows pass':26}{whole[0]:>5}/"
               f"{whole[1]:<3}{total:>7.0%}")
    band = 100 / math.sqrt(n_cases * runs)
    out.append(f"noise band: +/-{band:.1f} points")
    return "\n".join(out)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cases", default="evals/cases.jsonl")
    p.add_argument("--prompt", default="prompts/system.md")
    p.add_argument("--model", default=MODEL)
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--name", default=None)
    p.add_argument("--out", default="scorecard.md")
    a = p.parse_args()
    cases = load_cases(a.cases)
    name = a.name or Path(a.prompt).stem
    rows, per_run, whole, fails = score(
        cases, a.runs, load_system(a.prompt), a.model)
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
    rates = {k: v[0] / v[1] for k, v in rows.items() if v[1]}
    band = 100 / math.sqrt(len(cases) * a.runs)
    saved.write_text(json.dumps({"rates": rates,
        "per_run": per_run, "total": whole[0] / whole[1],
        "band": band, "fails": fails}))

if __name__ == "__main__":
    main()
