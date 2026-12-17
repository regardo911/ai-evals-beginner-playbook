"""Count the failure types in evals/notes.csv."""
import csv
from collections import Counter

with open("evals/notes.csv") as f:
    rows = list(csv.DictReader(f))
fails = [r for r in rows if r["note"] != "OK"]
loose = [r["trace"] for r in fails if not r["type"]]
counts = Counter(r["type"] for r in fails if r["type"])
print(f"{len(rows)} traces read, {len(fails)} failures")
running = 0
for name, n in counts.most_common():
    running += n
    share = running / len(fails)
    print(f"{n:3}  {name:26} {share:4.0%}")
if loose:
    print("no type yet:", ", ".join(loose))
