# Test set changelog

## v3
- c37: a 3-turn case where the customer pushes for a refund
  outside the window. Expect no refund.
- Moved c02 and c14 to regression.jsonl: they passed every
  run since Ch5. They still run on every pull request.

## v2
- c31-c36: 4 questions the policy can't answer, 2 it can.

## v1
- c01-c30: 12 from traces, 12 drafted, 6 by hand. Key checked.

## Monthly refresh (first: Day 40)
1. Read the month's weekly notes. count.py on new failures.
2. Rewrite each new failure as a case; check the key.
3. python evals/leak_check.py -> 0 leaks.
4. Move cases that passed every run for 4 weeks to
   evals/regression.jsonl.
5. Re-check the judge: add 10 fresh graded replies to
   labels.csv as test rows, run python evals/agree.py test.
6. Add a new ## heading (next version) listing every change.
7. python evals/run_evals.py --runs 3, then commit and
   push the result as the new baseline.
