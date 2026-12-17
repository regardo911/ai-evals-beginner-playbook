# Chapter 12: your next app gets evals on day one

Two folders. `my-evals/` is your `evals/` folder with Copper Kettle taken out, ready to point at any agent. `release-notes/` is the book's second app, built from that template.

## my-evals: the template

The files match Chapter 12's tree. `app.py` is the stub with the `run_agent` contract in its docstring; `CHECKS`, `STATE_CHECKS`, `RULES` and `MUST_PASS` start empty, and so do the three case files.

Its `evals.yml` has the `Run the regression set` step taken out: an empty `regression.jsonl` stops `run_evals.py` with a `ZeroDivisionError`, which would turn every pull request red. Put the step back (it's in `chapters/11-when-evals-lie/`) the day you move your first case into `regression.jsonl`.

Make it a template repo of your own. Copy `my-evals/` somewhere outside this clone, then from inside the copy:

```bash
git init
git add -A
git commit -m "evals template"
gh repo create <your-evals-repo> --private --source=. --push
gh repo edit --template
```

Every new app then starts from it:

```bash
gh repo create my-evals --template <you>/<your-evals-repo> --private --clone
```

For an app that already has a repo, copy `my-evals/evals/` and the workflow into it instead.

## Empty repo to first scorecard in 5 steps

1. Create from the template, or copy the folder.
2. Point `evals/app.py` at the app: `run_agent`, `load_system`, `MODEL`, and `POLICY` if it has rules to ground answers in.
3. Write 10 cases from real inputs in `evals/cases.jsonl`, and a line in `CHANGELOG.md`.
4. Write one check in `evals/checks.py` for each failure you can already name.
5. Run `python evals/run_evals.py --runs 3`.

Before step 2, it stops on the stub:

```
NotImplementedError: point this at your prompt
```

## release-notes: a second app on day one

A writing task with no tools and no database: merged pull-request titles in, customer release notes out, on `claude-haiku-5-5`. `prompts/style.md` is what the judge grades against. The cases are r01 to r10; the book prints three, and the rest plus `style.md` live here. It runs where it sits, on your key:

```bash
cd chapters/12-next-app/release-notes
python evals/run_evals.py --runs 3 --judge
```

You get a scorecard with four code rows (`ticket id leaked`, `change left out`, `internal change shown`, `too long`) and the judge's `plain words` row. The `plain words` row counts only after you check the judge the Chapter 6 way, against 20 release notes you grade yourself in `labels.csv`.

## Done when

The template creates a working `evals/` folder, the second app prints its first scorecard with your minutes logged in its `TIMELOG.md`, and the weekly 30-minute review is on your calendar with a first date. Chapter 12 has the agenda.

On your own agent, read 50 of its traces in the first week, the Chapter 3 way, and let the failure types reshape your rows.
