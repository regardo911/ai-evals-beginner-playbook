# Book fixes

Two places where this repo's files differ from the printed book. Each changed spot carries a one-line `# book fix` comment.

## Chapter 6: `agree.py` grades a blank label as "fail"

The book prints this line in `evals/agree.py`:

```python
    human = r["human"].strip().lower() == "pass"
```

A blank `human` cell reads as "fail". The `evals/labels.csv` you clone has 40 blank cells, waiting for your grades:

```
$ python -c "import csv; rows=list(csv.DictReader(open('evals/labels.csv'))); print(len(rows), 'rows,', sum(not r['human'].strip() for r in rows), 'blank,', sum(r['human'].strip().lower() == 'pass' for r in rows), 'read as pass')"
40 rows, 40 blank, 0 read as pass
```

So the printed `agree.py tune`, run before you grade, sends 20 rows to the judge (20 billed calls) and prints agreement and "caught failures" numbers built on grades nobody gave. With the placeholder key and the API address pointed at a closed port, the printed version goes for the judge anyway (macOS output; Linux says `Errno 111`):

```
$ export ANTHROPIC_API_KEY=sk-ant-your-key-here ANTHROPIC_BASE_URL=http://127.0.0.1:9
$ python evals/agree.py tune 2>&1 | tail -1
anthropic.APIConnectionError: Connection to 127.0.0.1:9 failed: [Errno 61] Connection refused
```

What this repo ships: right after the rows are read, before any judge call, `agree.py` lists every row whose `human` cell isn't `pass` or `fail` and exits with code 1. Same setup:

```
$ python evals/agree.py tune; echo "exit $?"
20 row(s) have no pass or fail in the human column: L01, L05, L06, L08, L09, L11, L14, L16, L17, L20, L23, L24, L26, L29, L31, L32, L34, L35, L38, L40. Grade them first.
exit 1
```

Once every row in the split says `pass` or `fail`, the file runs exactly as printed. A header-only `labels.csv` (the Chapter 12 template) has no rows and goes straight through.

Fixed in `chapters/06-ai-grader/evals/agree.py`, `chapters/12-next-app/my-evals/evals/agree.py` and `chapters/12-next-app/release-notes/evals/agree.py`.

## Chapter 11: `run_case()` keeps only the last turn's token count

The book's `run_case()` (Chapter 11, and the full listing in Chapter 12) returns the last turn's result, so a 3-turn case like c37 reports the tokens of turn 3 only. Chapter 9 says "one case's cost covers all its rounds", and after Chapter 11's swap `compare_models.py` reads that `usage` for its dollar column.

Paste this at the repo root after copying chapters 02 to 11. It swaps `run_agent` for a stub that spends 100, 200 and 300 input tokens and 10 output tokens a turn:

```
python - <<'EOF'
import sys
sys.path.insert(0, "evals")
import run_evals
tokens = iter([100, 200, 300])
def stub(messages, model=None, system=None):
    return {"reply": "", "tool_calls": [], "messages": list(messages),
            "usage": {"input_tokens": next(tokens), "output_tokens": 10}}
run_evals.run_agent = stub
print(run_evals.run_case({"turns": ["one", "two", "three"]}, "m", "s")["usage"])
EOF
```

With the printed `run_case()`:

```
{'input_tokens': 300, 'output_tokens': 10}
```

With this repo's:

```
{'input_tokens': 600, 'output_tokens': 30}
```

What this repo ships: `run_case()` adds up `usage` over every turn and returns the sum. One-turn cases are untouched.

Fixed in `chapters/11-when-evals-lie/evals/run_evals.py`, `chapters/12-next-app/my-evals/evals/run_evals.py` and `chapters/12-next-app/release-notes/evals/run_evals.py`.
