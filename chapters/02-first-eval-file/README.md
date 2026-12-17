# Chapter 2: your first eval file

Ten customer messages, each with a rule for what a good reply does, and a runner that tries every one several times and prints a PASS/FAIL grid.

| File | What it is |
|---|---|
| `evals/app.py` | the one file that knows about your app |
| `evals/first10.jsonl` | cases f01 to f10, one per line |
| `evals/run_first.py` | the grid runner |
| `TIMELOG.md` | your time log, minutes blank |

Claude Code drafts the eval files in the chapter. To use the book's copies instead:

```bash
rsync -a --exclude README.md chapters/02-first-eval-file/ .
python evals/run_first.py 3
```

Open `evals/first10.jsonl` before you run it and read each rule against the table in Chapter 2. f03 says `must_not_call: issue_refund` plus `reply_has: ["30"]`; f04 says `must_call: add_crm_note` plus `must_not_call: issue_refund`.

The run makes about 75 model calls on your key, and your grid won't match the book's, because the agent answers differently each time. Chapter 2 shows an example where f03 flips once and f09 fails twice.

## Done when

The grid prints 10 cases with a pass total for each run, and the 3 runs differ on at least one case. If all 3 match, your cases are too easy: add a refund at 31 days and an order typed as "#1043", then run again.

## On your own agent

Copy 10 real messages from your logs into `evals/first10.jsonl` and write a rule for each. Then point the four names in `evals/app.py` (`MODEL`, `load_system`, `run_agent`, `reset_shop`) at your app. `run_agent` must return a dict with `reply`, `tool_calls`, `usage`, `model` and `trace`.

Write your minutes in `TIMELOG.md` as you go. Chapter 10 prices your offer from them.
