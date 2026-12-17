# Chapter 6: an AI grader you can trust

Code can't grade tone. So `tone` and `grounded` go to a judge, a second model. It earns those two rows only after it agrees with your grades on answers it never saw while you tuned it.

Grade first. `evals/labels.csv` at the root has 40 replies and an empty `human` column; write `pass` or `fail` in every row by hand, then re-grade your first 10. This folder's `evals/labels_author.csv` holds the author's 40 grades. Don't open it yet. Once yours are done, `diff evals/labels.csv evals/labels_author.csv` shows every row where you and the author disagree.

```bash
rsync -a --exclude README.md chapters/06-ai-grader/ .
python evals/agree.py tune
```

Run before you've graded, `agree.py` stops ahead of any judge call and names the rows still blank:

```
20 row(s) have no pass or fail in the human column: L01, L05, L06, L08, L09, L11, L14, L16, L17, L20, L23, L24, L26, L29, L31, L32, L34, L35, L38, L40. Grade them first.
```

That stop is this repo's one change to the printed file ([BOOK-FIXES.md](../../BOOK-FIXES.md), Chapter 6). With every row graded, the same command hands back the judge's agreement numbers on your key: agreement, caught failures, and passed good answers, plus a reason for each miss. Tune on `tune` until it looks right, then:

```bash
python evals/agree.py test
python evals/agree.py all --flips
python evals/run_evals.py --runs 3 --judge
```

Run `test` once. If you edit the judge because of a test-row miss, those rows have become tuning rows, and you need fresh ones.

The other files: `judge.py` (one yes/no question per rule, `claude-opus-5-5`), `app.py` (now also exports `POLICY`), and `run_evals.py`, the complete file the chapter promises, with `--judge` and the judge rows placed after the code rows.

## The bar

At least 18 of the 20 `test` rows agree with you, at least 9 of the 10 real failures are caught across all 40, no more than 2 verdicts flip on a second run, and the scorecard shows `tone` and `grounded` as advisory rows judged on the first run. Write the judge's numbers next to it.

## On your own agent

Fill `labels.csv` with 40 real replies from your traces, about a quarter of them failures, split evenly between `tune` and `test`. Give `judge.py` one rule per failure type that code can't grade, and keep the judge on a different model from the agent.
