"""Copper Kettle's support agent: our own Messages API loop."""
import json
from pathlib import Path

import anthropic

from tools import TOOLS, call_tool

MODEL = "claude-sonnet-5-5"
HERE = Path(__file__).parent
POLICY = (HERE / "prompts/policy.md").read_text()

client = anthropic.Anthropic()
local = anthropic.Anthropic(base_url="http://localhost:11434",
                            api_key="ollama")

def load_system(path="prompts/system.md"):
    text = (HERE / path).read_text()
    return text.replace("{policy}", POLICY)

def run_agent(messages, model=MODEL, system=None,
              tools=TOOLS):
    system = system or load_system()
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    messages = list(messages)
    trace = [{"role": "system", "content": system}]
    trace += [dict(m) for m in messages]
    calls = []
    usage = {"input_tokens": 0, "output_tokens": 0}
    for _ in range(10):
        api = local if model.startswith("local/") else client
        resp = api.messages.create(
            model=model.removeprefix("local/"),
            max_tokens=1024, system=system,
            tools=tools, messages=messages)
        usage["input_tokens"] += resp.usage.input_tokens
        usage["output_tokens"] += resp.usage.output_tokens
        messages.append(
            {"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            break
        results = []
        for block in resp.content:
            if block.type != "tool_use":
                continue
            out = call_tool(block.name, block.input)
            calls.append({"name": block.name,
                          "input": block.input,
                          "output": out})
            trace.append({"role": "tool_call",
                          "name": block.name,
                          "input": block.input})
            trace.append({"role": "tool_result",
                          "content": out})
            results.append({"type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(out)})
        messages.append({"role": "user", "content": results})
    reply = "".join(b.text for b in resp.content
                    if b.type == "text")
    trace.append({"role": "assistant", "content": reply})
    return {"reply": reply, "tool_calls": calls,
            "usage": usage, "model": resp.model,
            "trace": trace, "messages": messages}

if __name__ == "__main__":
    import sys
    import time
    out = run_agent(" ".join(sys.argv[1:]))
    for c in out["tool_calls"]:
        print(f"[tool] {c['name']} {json.dumps(c['input'])}")
    print(out["reply"])
    live = HERE / "traces/live"
    live.mkdir(parents=True, exist_ok=True)
    name = f"live-{int(time.time())}"
    (live / f"{name}.json").write_text(json.dumps(
        {"id": name, "turns": out["trace"]}, indent=2))
