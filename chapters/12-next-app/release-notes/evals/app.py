"""The one file that knows about the release-notes writer."""
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MODEL = "claude-haiku-5-5"
POLICY = (ROOT / "prompts/style.md").read_text()
DB = None
TOOLS = []
client = anthropic.Anthropic()

def load_system(path="prompts/system.md"):
    return (ROOT / path).read_text()

def run_agent(messages, model=MODEL, system=None, tools=TOOLS):
    system = system or load_system()
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    resp = client.messages.create(
        model=model, max_tokens=600, system=system,
        messages=messages)
    reply = "".join(b.text for b in resp.content
                    if b.type == "text")
    used = {"input_tokens": resp.usage.input_tokens,
            "output_tokens": resp.usage.output_tokens}
    return {"reply": reply, "tool_calls": [],
            "usage": used, "model": resp.model,
            "trace": messages + [{"role": "assistant",
                                  "content": reply}],
            "messages": messages}

def reset_shop():
    """Nothing to reset: this app changes no data."""
