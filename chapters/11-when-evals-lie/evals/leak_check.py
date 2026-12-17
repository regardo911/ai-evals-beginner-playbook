"""Flag any case whose wording also sits in the system
prompt, the policy or a tool description."""
import json
import re

from app import TOOLS, load_system

def runs_of_words(text, n=5):
    words = re.findall(r"[a-z0-9$'-]+", text.lower())
    return {" ".join(words[i:i + n])
            for i in range(len(words) - n + 1)}

prompt_side = runs_of_words(load_system() + json.dumps(TOOLS))
leaks = 0
with open("evals/cases.jsonl") as f:
    for line in f:
        case = json.loads(line)
        text = case.get("input") or " ".join(case["turns"])
        shared = runs_of_words(text) & prompt_side
        if shared:
            leaks += 1
            print(f"LEAK {case['id']}: '{sorted(shared)[0]}'")
print(f"{leaks} case(s) share wording with the prompt side")
