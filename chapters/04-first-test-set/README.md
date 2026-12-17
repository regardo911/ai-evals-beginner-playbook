# Chapter 4: 30 cases and 6 held out

`evals/cases.jsonl` holds c01 to c30: 12 from the traces, 12 drafted by Claude Code, 6 written by hand. `evals/holdout.jsonl` holds h01 to h06, reworded from six of the sealed traces. Every line says `"checked": "JC"`, because the book's rule is that the AI drafts and a person checks the key. Change the initials to yours only on lines you checked against `prompts/policy.md` and the orders in `seed_db.py`.

```bash
rsync -a --exclude README.md chapters/04-first-test-set/ .
python seed_db.py
python agent.py "Refund A-0917 please, the tamper is too small."
```

The last line replays c01's bug on the agent you haven't changed yet, on your key; the line above it rebuilds the shop, which you do before every try. Your agent may or may not repeat the failure on a given run; Chapter 4 says what to do when it passes 3 of 3.

Success: 30 cases with a person's initials, 3 replayed bugs that each failed at least once in 3 runs (or were rewritten until they did, or marked "not reproduced"), and 6 reworded held-out cases. Then commit the set as version 1:

```bash
git add evals/cases.jsonl evals/holdout.jsonl seed_db.py
git commit -m "evals: test set v1 (30 cases, 6 held out)"
```

On your own agent, copy into your test data every record a case needs, or each run ends with "I couldn't find that order".
