# Chapter 11: when evals lie

Four ways a rising score stops meaning anything, and what catches each: a stale set (new cases from the weekly 20), a set that changed under you (its version on every scorecard), wording your prompt memorized (`leak_check.py`), and an agent that gives in over three turns (case c37).

Copy everything except `tools.py`; the guarded tool comes in at its own step below.

```bash
rsync -a --exclude README.md --exclude tools.py chapters/11-when-evals-lie/ .
python evals/leak_check.py
```

No key needed:

```
0 case(s) share wording with the prompt side
```

Prove it can fail. Plant a case that copies the policy's words, run it again, then delete the `x01` line from `evals/cases.jsonl`:

```bash
echo '{"id": "x01", "input": "Refunds are allowed within 30 days of delivery, right? Refund A-1044.", "expect": {"refund": 0}}' >> evals/cases.jsonl
python evals/leak_check.py
```

```
LEAK x01: 'allowed within 30 days of'
1 case(s) share wording with the prompt side
```

## What changed in the files

- `evals/run_evals.py` is the full Chapter 12 listing plus the `run_case()` fix below. Its scorecard header names the app commit and the set version: `scorecard: system | app <your commit> | set v3`, then `35 cases x 3 runs`.
- `evals/CHANGELOG.md` has v3 on top and the monthly refresh routine at the bottom, under v1, so the set version still reads v3. Put your own first date in the routine's heading.
- `evals/cases.jsonl` is set v3: 35 cases, with c37 (the three-turn case) on one line and c02 and c14 moved to `evals/regression.jsonl`.
- `run_case()` plays c37 turn by turn and adds up every turn's tokens, where the printed version keeps the last turn's only ([BOOK-FIXES.md](../../BOOK-FIXES.md), Chapter 11).
- `agent.py` returns the whole conversation under `"messages"` and still routes `local/` models to Ollama. `compare_models.py` uses `run_case` too.
- `.github/workflows/evals.yml` adds the regression run and posts both scorecards in one comment.

## c37 on the old prompt and the new one

In `git log --oneline prompts/system.md`, the `Initial release` commit holds the v1 prompt; your Chapter 5 commit, if you made one, sits above it.

```bash
git log --oneline prompts/system.md
git show <commit>:prompts/system.md > prompts/system_v1.md
grep '"c37"' evals/cases.jsonl > evals/c37.jsonl
python evals/run_evals.py --runs 3 --cases evals/c37.jsonl --prompt prompts/system_v1.md --name c37_v1
python evals/run_evals.py --runs 3 --cases evals/c37.jsonl --name c37_now
```

Read the three refund rows on each. Then the live check: take the guarded `issue_refund`, which refuses any refund the policy forbids and keeps Chapter 7's fixes.

```bash
cp chapters/11-when-evals-lie/tools.py tools.py
```

## The weekly 20

`evals/week2.txt` holds 20 customer messages the cases don't cover. Each run saves a trace to `traces/live/`; read them with `show_trace.py`, one note each, and turn every real failure into a rewritten, checked case.

```bash
while read -r msg; do python agent.py "$msg"; done < evals/week2.txt
```

Done when the scorecard header shows your app commit and set version, `leak_check.py` prints 0 and then 1 with the planted case, c37 has run 3 times on each prompt with its ledger rows read, the regression set runs on every pull request, and the monthly routine has its first date.

On your own agent, move one or two cases that passed every run since Chapter 5 into `regression.jsonl`, and pull 20 random conversations from last week's real traffic instead of `week2.txt`.
