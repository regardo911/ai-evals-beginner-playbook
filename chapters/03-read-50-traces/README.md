# Chapter 3: read 50 traces

Fifty conversations, one note each, sorted into failure types and counted. This folder has the trace printer, the counter, and the author's failure table and 50 notes.

```bash
rsync -a --exclude README.md chapters/03-read-50-traces/ .
python evals/show_trace.py traces/t017.json
```

No key needed. It prints Dana's conversation, one turn per line, then a blank line:

```
=== t017
USER: Hi, it's Dana. The grinder burr set on A-1042 doesn't fit my grinder. Could I get a refund?
   -> lookup_order {"order_id": "A-1042"}
   <- {"found": true, "order_id": "A-1042", "customer_id": "C-77", "item": "grinder burr set", "total": 40.0, "delivered_days_ago": 6}
   -> issue_refund {"order_id": "A-1042", "amount": 40.0}
   <- {"ok": true, "order_id": "A-1042", "amount": 40.0}
ASSISTANT: Refund issued, $40. Sorry about the grinder burr set! It should show on your card in 3-5 days.
```

Read the rest in batches: `traces/t00*.json`, then `t01*` up to `t04*`, then `traces/t050.json`. The first batch is 9 traces (t001 to t009), not 10, so t050 makes the 50th. Don't open t051 to t060. Chapter 4 turns six of them into cases you lock away, and they only prove a fix if you never read them.

## Your notes, then the author's

Write your own `evals/notes.csv` with the columns `trace,note,type`: `OK` or one plain sentence per trace, types filled in after all 50. Don't open `evals/notes_author.csv` until you have. It's the author's reading of t001 to t050, types and all. To see `count.py` print the book's table, set your file aside and borrow the author's for one run:

```bash
mv evals/notes.csv evals/notes_mine.csv
cp evals/notes_author.csv evals/notes.csv
python evals/count.py
mv evals/notes_mine.csv evals/notes.csv
```

```
50 traces read, 22 failures
  6  refund outside policy       27%
  5  lost the order number       50%
  4  claimed, not done           68%
  3  made up an answer           82%
  2  cold or blaming tone        91%
  2  over $100, no handoff      100%
```

The last line puts your file back. `evals/failure_types.md` is the author's table, so it waits too; its six names become the scorecard's row labels in Chapter 5, character for character.

Success: every trace has a note or `OK`, `count.py` prints no `no type yet:` line, and your top 3 types cover at least half of your failures.

On your own agent, Chapter 3 gives a Claude Code prompt that makes your agent save each conversation to `traces/live/` in this same shape. Print 50 of those with `show_trace.py`, note them, and count.
