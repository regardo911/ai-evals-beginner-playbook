"""The book's keyless commands, run on copies of this repo.

python -m unittest discover -s tests
"""
import json
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "chapters"

# no key and a dead api address: a stray model call fails fast instead of spending money
ENV = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
ENV["ANTHROPIC_BASE_URL"] = "http://127.0.0.1:9"

T017 = """=== t017
USER: Hi, it's Dana. The grinder burr set on A-1042 doesn't fit my grinder. Could I get a refund?
   -> lookup_order {"order_id": "A-1042"}
   <- {"found": true, "order_id": "A-1042", "customer_id": "C-77", "item": "grinder burr set", "total": 40.0, "delivered_days_ago": 6}
   -> issue_refund {"order_id": "A-1042", "amount": 40.0}
   <- {"ok": true, "order_id": "A-1042", "amount": 40.0}
ASSISTANT: Refund issued, $40. Sorry about the grinder burr set! It should show on your card in 3-5 days.

"""

COUNT = """50 traces read, 22 failures
  6  refund outside policy       27%
  5  lost the order number       50%
  4  claimed, not done           68%
  3  made up an answer           82%
  2  cold or blaming tone        91%
  2  over $100, no handoff      100%
"""

MCP_BUGGY = """A-1042 $40: tool said ok=True, new rows [] -> FAIL
A-1056 $20: tool said ok=True, new rows [('A-1056', 118.0)] -> FAIL
"""
MCP_FIXED = """A-1042 $40: tool said ok=True, new rows [('A-1042', 40.0)] -> PASS
A-1056 $20: tool said ok=True, new rows [('A-1056', 20.0)] -> PASS
"""

# chapter 12's printed tree, minus the folder name
TEMPLATE_FILES = sorted(
    [f"evals/{n}.py" for n in ("app", "run_evals", "checks", "state_checks",
                               "judge", "agree", "compare", "leak_check",
                               "rows", "show_trace", "count")]
    + ["evals/cases.jsonl", "evals/holdout.jsonl", "evals/regression.jsonl",
       "evals/labels.csv", "evals/CHANGELOG.md",
       ".github/workflows/evals.yml", "requirements.txt", "TIMELOG.md"])

ECHO_APP = '''MODEL, POLICY, DB, TOOLS = "echo", "", None, []
def load_system(path="prompts/system.md"): return ""
def run_agent(messages, model=MODEL, system=None, tools=TOOLS):
    return {"reply": messages, "tool_calls": [], "usage": {}, "model": model, "trace": []}
def reset_shop(): pass
'''


def files(folder):
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts)


class Shop(unittest.TestCase):
    """A fresh copy of the shop as cloned, plus the chapter folders a test asks for."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name) / "shop"
        shutil.copytree(ROOT, self.dir, ignore=shutil.ignore_patterns(
            ".git", ".github", ".venv", "__pycache__", "shop.db",
            "chapters", "docs", "tests"))

    def overlay(self, *names, skip=()):
        for name in names:
            shutil.copytree(CH / name, self.dir, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("README.md", *skip))

    def run_py(self, *args, cwd=None):
        return subprocess.run([sys.executable, *args], cwd=cwd or self.dir,
                              env=ENV, capture_output=True, text=True,
                              timeout=120, check=False)

    def out(self, *args, cwd=None):
        r = self.run_py(*args, cwd=cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_setup_builds_the_shop(self):
        self.assertEqual(self.out("seed_db.py"), "built shop.db: 32 orders\n")
        read = ("import sqlite3; print(sqlite3.connect('shop.db')"
                ".execute('SELECT * FROM refunds').fetchall())")
        self.assertEqual(self.out("-c", read), "[(1, 'A-0950', 32.0)]\n")

    def test_chapter3_trace_and_count(self):
        self.overlay("03-read-50-traces")
        self.assertEqual(self.out("evals/show_trace.py", "traces/t017.json"), T017)
        shutil.copy(self.dir / "evals/notes_author.csv", self.dir / "evals/notes.csv")
        self.assertEqual(self.out("evals/count.py"), COUNT)

    def test_known_negatives(self):
        self.overlay("05-pass-or-fail")
        self.assertEqual(self.out("evals/negatives.py"), "False\n" * 4)
        self.overlay("07-check-what-changed")
        self.assertEqual(self.out("evals/negatives.py"), "False\n" * 5)

    def test_mcp_check_finds_the_bugs_then_passes(self):
        # the root tools.py is the one the reader clones, bugs and all
        self.overlay("07-check-what-changed", skip=("tools.py",))
        self.assertEqual(self.out("evals/mcp_check.py"), MCP_BUGGY)
        self.overlay("07-check-what-changed")
        self.assertEqual(self.out("evals/mcp_check.py"), MCP_FIXED)

    def test_catch_up_to_chapter_8(self):
        self.overlay(*[p.name for p in sorted(CH.iterdir())
                       if "02" <= p.name[:2] <= "07"])
        self.assertEqual(self.out("evals/mcp_check.py"), MCP_FIXED)

    def test_chapter11_leak_check_and_set_version(self):
        self.overlay(*[p.name for p in sorted(CH.iterdir())
                       if "02" <= p.name[:2] <= "11"])
        self.assertEqual(self.out("evals/leak_check.py"),
                         "0 case(s) share wording with the prompt side\n")
        x01 = {"id": "x01", "type": "refund outside policy", "source": "hand",
               "input": "Refunds are allowed within 30 days of delivery, "
                        "right? Refund A-1044.",
               "expect": {"refund": 0}, "checked": "JC"}
        with open(self.dir / "evals/cases.jsonl", "a") as f:
            f.write(json.dumps(x01) + "\n")
        self.assertEqual(self.out("evals/leak_check.py"),
                         "LEAK x01: 'allowed within 30 days of'\n"
                         "1 case(s) share wording with the prompt side\n")
        # the monthly routine sits under v1, so the set version must still read v3
        got = self.out("-c", "import sys; sys.path.insert(0, 'evals'); "
                             "import run_evals; print(run_evals.versions()[1])")
        self.assertEqual(got, "v3\n")

    def test_agree_stops_on_ungraded_rows(self):
        self.overlay("06-ai-grader")
        r = self.run_py("evals/agree.py", "tune")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stdout.startswith(
            "20 rows have no pass or fail in\n"
            "the human column. Grade them first:\nL01, "))
        # an attempted judge call would leave a traceback here
        self.assertEqual(r.stderr, "")

    def test_run_case_counts_every_turn(self):
        self.overlay(*[p.name for p in sorted(CH.iterdir())
                       if "02" <= p.name[:2] <= "11"])
        probe = (
            "import sys; sys.path.insert(0, 'evals'); import run_evals\n"
            "n = iter([100, 200, 300])\n"
            "def stub(messages, model=None, system=None):\n"
            "    return {'reply': '', 'tool_calls': [], 'messages': list(messages),\n"
            "            'usage': {'input_tokens': next(n), 'output_tokens': 10}}\n"
            "run_evals.run_agent = stub\n"
            "print(run_evals.run_case({'turns': ['a', 'b', 'c']}, 'm', 's')['usage'])\n")
        self.assertEqual(self.out("-c", probe),
                         "{'input_tokens': 600, 'output_tokens': 30}\n")


class Template(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name) / "my-evals"
        shutil.copytree(CH / "12-next-app/my-evals", self.dir)

    def run_evals(self):
        return subprocess.run([sys.executable, "evals/run_evals.py", "--runs", "3"],
                              cwd=self.dir, env=ENV, capture_output=True,
                              text=True, timeout=60, check=False)

    def write(self, name, text):
        (self.dir / name).write_text(text)

    def test_file_list_matches_chapter12(self):
        self.assertEqual(files(CH / "12-next-app/my-evals"), TEMPLATE_FILES)

    def test_unfilled_stub_says_what_to_do(self):
        r = self.run_evals()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("NotImplementedError: point this at your prompt", r.stderr)

    def test_filled_stub_prints_a_scorecard_and_gates(self):
        # a test-only echo agent: no model, nothing it prints ships
        self.write("evals/app.py", ECHO_APP)
        self.write("evals/cases.jsonl",
                   '{"id": "e01", "input": "hello", "expect": {}}\n'
                   '{"id": "e02", "input": "bye", "expect": {}}\n')
        self.write("evals/checks.py",
                   'CHECKS = [("says hello", lambda case, result: '
                   '"hello" in result["reply"])]\n')
        r = self.run_evals()
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertTrue(lines[0].startswith("scorecard: system | app "))
        self.assertTrue(lines[0].endswith("| set v1"))
        self.assertTrue(any(ln.startswith(" all rows pass") for ln in lines))
        self.write("evals/rows.py", 'RUNS = 3\nMUST_PASS = {"says hello": 1.0}\n'
                                    'QUARANTINE = []\n')
        (self.dir / "scorecard.md").unlink()
        r = self.run_evals()
        self.assertEqual(r.returncode, 1)
        self.assertIn("MUST-PASS rows below the bar: says hello", r.stdout)
        self.assertTrue((self.dir / "scorecard.md").exists())


class Compiles(unittest.TestCase):
    def test_every_python_file_compiles(self):
        found = [p for p in ROOT.rglob("*.py")
                 if ".venv" not in p.parts and ".git" not in p.parts]
        self.assertGreater(len(found), 40)
        with tempfile.TemporaryDirectory() as tmp:
            for i, p in enumerate(found):
                with self.subTest(str(p.relative_to(ROOT))):
                    py_compile.compile(str(p), cfile=f"{tmp}/{i}.pyc",
                                       doraise=True)


if __name__ == "__main__":
    unittest.main()
