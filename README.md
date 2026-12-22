# AI Evals Beginner Playbook: companion code

**Run one command and see which mistakes your AI agent makes, how often, and whether your last change helped.**

Companion code to the book *AI Evals Beginner Playbook with Claude Code*, from [youcanbuildthings.com](https://youcanbuildthings.com).

A small support agent for a pretend coffee-gear shop, Copper Kettle: its database, 60 sample conversations written for the book, and the eval files you write, one folder per chapter. An *eval* is a set of test cases you run on your agent several times, each answer checked against a rule you wrote (Chapter 2). A *trace* is the full record of one conversation: what the customer said, every tool the agent called, what came back (Chapter 3). Pick your line below.

![Headline: Test your AI agent with one command. See which mistakes it makes, and how often. A dark panel shows three outputs from the book: count.py ranking the failures found in 50 sample conversations, mcp_check.py catching two refunds the tool called ok that never landed correctly in the database, and a compare.py example that keeps a new prompt. Below, two cards list the sample shop's files and the 11 chapter folders you write.](docs/images/hero.png)

## Start here

### "I'm reading along from Chapter 2"

Most readers start here. Clone the repo, step in, and run the book's setup:

```bash
git clone https://github.com/regardo911/ai-evals-beginner-playbook.git
cd ai-evals-beginner-playbook
python3 -m venv .venv
source .venv/bin/activate
python --version
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-your-key-here
python seed_db.py
```

The last line builds the shop's database and prints `built shop.db: 32 orders`. If `python --version` prints `Python 3.9.6`, that's the Mac's system Python (pip then stops with `No matching distribution found`): delete `.venv` and make it again with `python3.13 -m venv .venv`. Put your own key in the `export` line. Every Claude call in the book's scripts is billed to it, by the token, starting with `python agent.py "Where is my order A-1042?"`, which prints the tool call and the agent's reply.

### "I skipped ahead, or my files broke"

Each folder in `chapters/` holds the files that chapter has you write, at the same paths as the root. Copy folders 02 up to the one before your chapter, in order. Starting at Chapter 6 or later, also keep the Chapter 5 winner: `cp prompts/system_v2.md prompts/system.md`. Saved runs in `evals/results/` come only from your own runs. To start Chapter 8:

```bash
for n in 02 03 04 05 06 07; do rsync -a --exclude README.md chapters/$n-*/ .; done
```

To start Chapter 11, run the same line with `02 03 04 05 06 07 08 09 10`. Don't run it over chapters you worked through yourself: it overwrites your own copies of those files with the book's.

### "I have my own agent"

The Chapter 12 template is the eval folder with Copper Kettle taken out. From the folder that holds both this clone and your app, copy it in and add the Claude SDK to your app's own requirements file:

```bash
cp -R ai-evals-beginner-playbook/chapters/12-next-app/my-evals/evals your-app/
cd your-app
echo 'anthropic>=2.22,<3' >> requirements.txt
pip install 'anthropic>=2.22,<3'
```

Then the book's last four steps:

1. Fill in `evals/app.py`: `run_agent`, `load_system`, `MODEL`, `POLICY` if your app has rules to ground answers in, and `reset_shop` if it has data to put back. The docstring at the top lists the dict `run_agent` must return.
2. Write 10 cases in `evals/cases.jsonl`, one JSON object per line, from real messages. Add a line under `## v1` in `evals/CHANGELOG.md`.
3. Write one check in `evals/checks.py` for each failure you can already name, and add it to `CHECKS`.
4. Run `python evals/run_evals.py --runs 3` for your first scorecard, built from your agent's real replies.

When you reach Chapter 8, copy `chapters/12-next-app/my-evals/.github/workflows/evals.yml` into your repo's `.github/workflows/`.

### "I finished the book and want the files"

[The copy table](#the-copy-table) lists every chapter's files and where they go. To check one of yours against the book's final version:

```bash
diff evals/run_evals.py chapters/11-when-evals-lie/evals/run_evals.py
```

## The copy table

Every file goes to the same path at your repo root, except chapter 12's two folders: `my-evals/` becomes a new repo or goes into your app's repo, and `release-notes/` runs where it sits.

| Folder | Files |
|---|---|
| `02-first-eval-file` | `evals/app.py`, `evals/first10.jsonl`, `evals/run_first.py`, `TIMELOG.md` |
| `03-read-50-traces` | `evals/show_trace.py`, `evals/count.py`, `evals/failure_types.md`, `evals/notes_author.csv` |
| `04-first-test-set` | `evals/cases.jsonl` (30 cases), `evals/holdout.jsonl` |
| `05-pass-or-fail` | `evals/checks.py`, `evals/negatives.py`, `evals/run_evals.py`, `evals/compare.py`, `prompts/system_v2.md` |
| `06-ai-grader` | `evals/judge.py`, `evals/agree.py`, `evals/app.py`, `evals/run_evals.py`, `evals/labels_author.csv` |
| `07-check-what-changed` | `tools.py`, `shop_mcp.py`, `evals/state_checks.py`, `evals/mcp_check.py`, `evals/checks.py`, `evals/negatives.py`, `evals/app.py`, `evals/run_evals.py`, `evals/cases.jsonl` (36), `evals/CHANGELOG.md` |
| `08-every-change` | `evals/rows.py`, `evals/run_evals.py`, `.github/workflows/evals.yml` |
| `09-pick-your-model` | `agent.py`, `evals/rates.py`, `evals/compare_models.py` |
| `10-get-paid` | `portfolio/case-study.md`, `portfolio/offer.md` |
| `11-when-evals-lie` | `agent.py`, `tools.py`, `evals/run_evals.py`, `evals/leak_check.py`, `evals/compare_models.py`, `evals/cases.jsonl` (35), `evals/regression.jsonl`, `evals/CHANGELOG.md`, `.github/workflows/evals.yml` |
| `12-next-app` | `my-evals/` (the template), `release-notes/` (the second app) |

## Chapter map

| Chapter | What you build | The command | Success looks like |
|---|---|---|---|
| 1 | nothing to build; read it first | | |
| 2 | 10 cases with rules, and a runner | `python evals/run_first.py 3` | a PASS/FAIL grid where the 3 runs differ on at least 1 case |
| 3 | one note per trace, sorted into failure types | `python evals/count.py` | no `no type yet:` line; the top 3 types cover half the failures or more |
| 4 | 30 cases with a key you checked, 6 held out | `git commit` the set | 30 of 30 cases carry your initials; 3 replayed bugs failed at least once |
| 5 | code checks, the runner, a prompt comparison | `python evals/run_evals.py --runs 3` | a pass rate per failure type, and `compare.py` says KEEP for the prompt you kept |
| 6 | a judge, checked against your own 40 grades | `python evals/agree.py test` | 18 of 20 or better on the test half, 9 of 10 failures caught, 2 flips in 40 at most |
| 7 | checks that read the database, two "I don't know" rows | `python evals/mcp_check.py` | FAIL, FAIL on the tools you cloned; PASS, PASS after the fix |
| 8 | the pull-request job and must-pass rows | a pull request that breaks the prompt | the scorecard posts as a comment and the check goes red |
| 9 | 3 models on your own cases | `python evals/compare_models.py` + 3 model IDs | a filled table and a written decision citing 2 numbers |
| 10 | a case study and an offer | none | a before and after with the noise band, and 3 sends logged |
| 11 | a versioned set, a leak check, a 3-turn case | `python evals/leak_check.py` | 0 leaks, and 1 with the planted case |
| 12 | a template and a second app | `python evals/run_evals.py --runs 3` | the second app prints its first scorecard |

## How a scorecard is put together

![The 13 scorecard rows in three columns by who grades them: seven code checks, four state checks that read shop.db, and two AI grader rows. Four rows carry a must-pass star.](docs/images/rows.png)

Six of the 13 rows are your Chapter 3 failure types; Chapters 5 to 7 add the other seven. Each row counts only the cases its check applies to, so read the count before the percentage. Code and state checks are plain Python: the same reply always gets the same verdict. That's why only they can be must-pass.

## What it needs to run

- Python 3.10 or newer, the two packages in `requirements.txt` (`anthropic` and `mcp`), and `rsync` for the copy lines (macOS and Linux ship it).
- A Claude API key, for the commands that hand back what the model did: the agent's replies, the scorecard, the judge's agreement numbers and the 3-model table. Your numbers come from your runs, billed to your key.
- These run with no key and no network: `seed_db.py`, the refunds one-liner from Chapter 7, `evals/show_trace.py`, `evals/count.py`, `evals/negatives.py`, `evals/mcp_check.py`, `evals/leak_check.py`, and `evals/compare.py` on two runs you saved.

`python -m unittest discover -s tests` checks those keyless outputs against the book's, plus the Chapter 6 stop on ungraded rows, the Chapter 11 token count and the Chapter 12 template. It copies your working folder, so run it in a fresh clone: after your Chapter 7 fix, its bug test fails. [BOOK-FIXES.md](BOOK-FIXES.md) lists every place where this repo differs from the printed book. Right now there are none.

## Contributing

Found a place where the repo and the book disagree? Open an issue and name the chapter. Book files stay as printed; a change goes in BOOK-FIXES.md or it doesn't go in.

## License

MIT. See [LICENSE](LICENSE).

*Educational software, provided as-is, with no warranty.*
