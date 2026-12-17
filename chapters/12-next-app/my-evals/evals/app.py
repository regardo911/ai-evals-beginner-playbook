"""The one file that knows about your app. Every other file
in evals/ imports these names from here and nowhere else.

run_agent(messages, model=..., system=...) must return a dict:
  reply       the final text
  tool_calls  a list of {"name", "input", "output"} (or [])
  usage       {"input_tokens": n, "output_tokens": n}
  model       the model that answered
  trace       the conversation, for show_trace.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

MODEL = "claude-sonnet-5-5"
POLICY = ""   # the text your judge grades claims against
DB = None     # your app's data store, if it has one
TOOLS = []    # the tools your agent can call, if any

def load_system(path="prompts/system.md"):
    raise NotImplementedError("point this at your prompt")

def run_agent(messages, model=MODEL, system=None, tools=TOOLS):
    raise NotImplementedError("point this at your app")

def reset_shop():
    """Put your app's data back to a known state."""
