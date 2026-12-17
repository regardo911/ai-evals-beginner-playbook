# Chapter 5: pass or fail, never 6.8

This is where the scorecard is born.

| File | What it does |
|---|---|
| `evals/checks.py` | six checks, each returning `True`, `False` or `None` |
| `evals/negatives.py` | results each check must fail |
| `evals/run_evals.py` | runs every case, prints the scorecard, saves the run |
| `evals/compare.py` | KEEP or NOT PROVEN for two saved runs |
| `prompts/system_v2.md` | your v1 prompt plus a refund-rule block |

## 1. The checks and the first scorecard

Take the `evals/` files now and leave the prompt for later; the chapter breaks your own v1 prompt before v2 exists.

```bash
rsync -a chapters/05-pass-or-fail/evals/ evals/
python evals/negatives.py
```

No key needed. It prints:

```
False
False
False
False
```

Then the first scorecard, on your key:

```bash
time python evals/run_evals.py
```

One row per failure type, a count before every percentage, and a noise band on the last line: ±18.3 points for 30 cases × 1 run, ±10.5 for × 3. The run also writes `scorecard.md` and saves itself as `evals/results/system.json`.

## 2. Break it on purpose, then record the baseline

Delete the `Follow this policy exactly:` line and the `{policy}` line from `prompts/system.md` and run `python evals/run_evals.py` again. Rows that fell get a `!! was` mark. Then put the prompt back and record the real baseline:

```bash
git checkout prompts/system.md
python evals/run_evals.py --runs 3
```

## 3. Two prompts, one winner

Now take `system_v2.md`, run it, and compare the two saved runs, naming the row the change aims at:

```bash
cp chapters/05-pass-or-fail/prompts/system_v2.md prompts/
python evals/run_evals.py --runs 3 --prompt prompts/system_v2.md
python evals/compare.py system system_v2 "refund outside policy"
```

`compare.py` says KEEP when the `all rows pass` total moved by more than the noise band, or when the worst new run beat the best old run on the row you named. Anything else is NOT PROVEN. Then the 6 held-out cases, under their own names so they leave your 30-case results alone:

```bash
python evals/run_evals.py --runs 3 --cases evals/holdout.jsonl --name holdout_v1
python evals/run_evals.py --runs 3 --cases evals/holdout.jsonl --prompt prompts/system_v2.md --name holdout_v2
python evals/compare.py holdout_v1 holdout_v2 "refund outside policy"
```

Six cases can't prove much alone (the band is ±23.6 points); you want the target row moving the same way it did on the 30.

## 4. Keep the winner

```bash
cp evals/results/system.json evals/results/system_v1.json
cp prompts/system_v2.md prompts/system.md
python evals/run_evals.py --runs 3
git add prompts/system.md evals/
git commit -m "prompt: check refund rules before issue_refund"
```

The first line keeps the old baseline as `system_v1`. Chapter 10's case study reads it as your "before".

## Done when

One command prints a pass rate per failure type, `negatives.py` prints four `False`, the broken prompt drops at least one row, `compare.py` says KEEP for the prompt you kept, and the held-out read for that row sits beside it.

## On your own agent

Have Claude Code draft one function per pile in your `evals/failure_types.md`, in the shape of `checks.py`, skipping the piles you marked "judge". Read every function, then add a line to `negatives.py` for each one, a result it must fail. Start the loop with the lowest row on your own baseline, which may not be the biggest pile from your traces.
