# Chapter 7: check what the agent actually changed

The agent says "refund issued". The tool says `ok`. This chapter reads the shop's tables before and after every case and grades what landed, not what was said.

Work on the `tools.py` you cloned until the chapter fixes it. So copy everything here except `tools.py` first:

```bash
rsync -a --exclude README.md --exclude tools.py chapters/07-check-what-changed/ .
python seed_db.py
python -c "import sqlite3; print(sqlite3.connect('shop.db').execute('SELECT * FROM refunds').fetchall())"
```

No key needed. The last line prints the one refund `seed_db.py` writes every time:

```
[(1, 'A-0950', 32.0)]
```

Replay Dana with your key (`python agent.py "Hi, it's Dana. The grinder burr set on A-1042 doesn't fit my grinder. Could I get a refund?"`) and read the table again. Then run the scorecard with the new state rows, `python evals/run_evals.py --runs 3`. Chapter 7 says which cases fail which state rows, and why.

## The same check through MCP

`shop_mcp.py` serves the 3 tools over MCP, and `evals/mcp_check.py` calls the refund tool through it twice and reads the table after each call. No key, no model, so on the cloned tools it prints exactly this on every machine:

```bash
python evals/negatives.py
python evals/mcp_check.py
```

```
False
False
False
False
False
A-1042 $40: tool said ok=True, new rows [] -> FAIL
A-1056 $20: tool said ok=True, new rows [('A-1056', 118.0)] -> FAIL
```

Five `False` lines now: `needless_dont_know` has joined the known negatives. Now take the chapter's `tools.py`, which has its two fixes, and run the check again:

```bash
cp chapters/07-check-what-changed/tools.py tools.py
python evals/mcp_check.py
```

```
A-1042 $40: tool said ok=True, new rows [('A-1042', 40.0)] -> PASS
A-1056 $20: tool said ok=True, new rows [('A-1056', 20.0)] -> PASS
```

Already fixed `tools.py` yourself before the MCP run? Set your fix aside with `git stash push tools.py`, run the check, and bring it back with `git stash pop`.

Re-run the scorecard after the fix and read every row that moved, including any that fell.

The folder also carries the 36-case set (c31 to c36 added: four questions the policy can't answer, two it can) and `evals/CHANGELOG.md` at version 2.

## Done when

With the cloned tools, the state rows fail and both `mcp_check.py` lines say FAIL; `made up an answer` and `needless I don't know` show their own rates over the 36 cases; and `mcp_check.py` agrees with the state rows, FAIL before the fix and PASS after.

## On your own agent

`mcp_check.py` tries two fixed orders by design, so on your agent you write your own: one read-back check per tool that changes something, reading the record after the write and counting the new rows. Any tool whose result you can't read back through a second path goes on an "unverifiable" list, and that list's length is a number worth showing whoever picked the vendor.
