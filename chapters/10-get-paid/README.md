# Chapter 10: the case study and the offer

Two one-page files, both with blanks that only your own saved scorecards and your own time log can fill.

```bash
rsync -a --exclude README.md chapters/10-get-paid/ .
```

`portfolio/case-study.md` is the chapter's shape. Every `__` comes from a file you can open: `evals/results/*.json` (including `system_v1.json`, your "before" from Chapter 5) and the judge numbers you wrote beside `judge.py`. The two Dana lines are `mcp_check.py`'s real output, the same on every machine. The counts in "What I did" are the sample's, so change them if your notes found something else.

`portfolio/offer.md` holds the offer, the monthly upkeep section (it's for after the first setup is delivered), and the send log at the bottom. Price it from `TIMELOG.md`: your minutes for Chapters 2 to 8, about double that for a client's messier app, times a rate you'd be glad to work for.

Three resume lines, each with what you built, its number, and the words from the ad you're answering:

```
- Built a __-case eval suite with pass/fail rubrics for __, run on every pull request; lifted __ from __% to __% on held-out cases.
- Built and checked an LLM judge for __ against __ human labels: __ of __ agreement on the held-out half, __ of __ real failures caught.
- Ran a __-model comparison on __'s own test set (pass rate, cost per finished task, latency) and wrote the switch decision behind the production model.
```

Done when the case study shows a before and an after from your own scorecards with the held-out read and the noise band beside them, the offer has a scope, a price and a delivery time, and 3 sends are logged with a date and what you sent.

On an agent you built at work, publish the method and the shape of the result, not your employer's numbers, unless you have permission.
