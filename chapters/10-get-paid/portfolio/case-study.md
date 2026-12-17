# Copper Kettle support agent: from guessing to a scorecard

The agent: a support agent for an online shop, built on
the Claude API with 3 tools (look up an order, refund it,
note the customer's record).

What I did
- Read 50 conversations and sorted 22 failures into 6
  types. The top 3 types held 15 of the 22.
- Built 36 test cases with an answer key I checked by
  hand, plus 6 held-out cases no fix ever saw.
- Wrote code checks, database checks, and a judge for tone
  that agreed with my own grades on __ of 20 held-out
  answers.
- Put the scorecard on every pull request.

What changed (__ cases x 3 runs, noise band +/-__)
- refund outside policy: __% -> __%
- held-out refund cases: __ of __ -> __ of __
- all rows pass: __% -> __%

A silent bug the database caught
The agent told a customer "Refund issued, $40". The
refunds table had no row for it:
  A-1042 $40: tool said ok=True, new rows [] -> FAIL
After the fix:
  A-1042 $40: tool said ok=True, new rows [('A-1042', 40.0)] -> PASS

Model choice: kept __ over __ and __ (pass rate __ vs __,
cost per finished task __x).
Files: link to the repo.
