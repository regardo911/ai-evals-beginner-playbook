# Chapter 8: every change runs the scorecard

By the end of this chapter, every pull request on your copy runs the scorecard 3 times per case, posts it as a comment, and turns the check red when a must-pass row falls below its bar.

| File | What it does |
|---|---|
| `evals/rows.py` | `RUNS = 3`, the must-pass rows and their bars, the quarantine list |
| `evals/run_evals.py` | the whole runner after Chapter 8: a `*` on must-pass rows, a second tally that skips quarantined cases, exit 1 last |
| `.github/workflows/evals.yml` | the pull-request job |

## Copy the files, then pick your must-pass rows from your own main

```bash
rsync -a --exclude README.md chapters/08-every-change/ .
python evals/run_evals.py
```

The runner now does 3 runs by default. The sample's `rows.py` lists four rows at `1.0` and assumes main already passes all four on every run. Until yours does, start with the two state rows, `refund landed` and `no refund on a no`: keep a code row in `MUST_PASS` only if your main run shows it at 100%, and leave judge rows out. Run it again and confirm it exits 0 on main.

![The 13 scorecard rows by who grades them. The four starred rows are the sample's must-pass rows; AI grader rows never block.](../../docs/images/rows.png)

## Put it on a repo you own

You can't push to this repository or add secrets to it, so keep it as `upstream` and give your copy its own private repo (GitHub CLI, `gh auth login` once):

```bash
git remote rename origin upstream
gh repo create my-copper-kettle --private --source=. --push
```

The copy above put `evals.yml` in `.github/workflows/` at your root, the only place GitHub runs workflows from. Then add the `ANTHROPIC_API_KEY` secret, either with `/install-github-app` in Claude Code or under Settings, then Secrets and variables, then Actions.

`.github/workflows/ci.yml` is this repo's own test job. It checks the repository name first, so it skips itself in `my-copper-kettle`.

Mind the cost before you open pull requests: every push to an open pull request runs your 36 cases 3 times on your API key. The job skips `--judge`, so the judge's calls stay out of it.

## Commit the baseline, then break it on purpose

The `!! was` marks compare against `evals/results/system.json`, and CI only sees what you committed:

```bash
git checkout main && git pull
python evals/run_evals.py
git add .github evals tools.py shop_mcp.py
git commit -m "evals: main baseline"
git push
```

Then open a pull request that deletes the `Follow this policy exactly:` and `{policy}` lines from `prompts/system.md`. The scorecard lands as a comment, the job log ends with `MUST-PASS rows below the bar:`, and the check goes red. Close it without merging. For red to block a merge, make the `scorecard` job a required status check in your branch protection or ruleset.

A case that fails a starred row in 1 of 3 runs, with no cluster behind it, goes in `QUARANTINE` with a date and a reason; it still runs and prints, and stops counting toward the gate.

## Done when

The broken-prompt pull request gets the scorecard as a comment, a starred row below its bar and a red check, and your flaky case sits in quarantine with a date.

On a paid Claude plan, with bug-fix history in your repo, start Claude Code without your key (`env -u ANTHROPIC_API_KEY claude`) and type `/eval-builder` at the repo root. It prints Recall and Noise for Claude Code's own review of your past pull requests. Chapter 8 lists what else it needs: telemetry on, a full clone, a session model other than Opus 5.

## On your own agent

Copy `evals.yml` into your app repo's `.github/workflows/`. Build `MUST_PASS` from your main branch's own run: only code rows that already hold 100% on every run, and only the ones that guard real damage.
