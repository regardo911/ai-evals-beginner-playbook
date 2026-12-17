"""An AI grader (an LLM judge): one yes/no question per rule.
Check it with agree.py before its rows count."""
import anthropic
from pydantic import BaseModel

from app import POLICY

JUDGE_MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()

class Verdict(BaseModel):
    reason: str
    passed: bool

RULES = {
    "plain words": (
        "Could a customer with no technical background "
        "understand every line? Fail it if any line uses "
        "jargon, a function name or a code term."),
}

PROMPT = """You grade one reply from an AI app. Answer one
question about it.

QUESTION: {question}

REFERENCE:
{policy}

USER WROTE: {customer}
APP REPLIED: {reply}

Give your reason in one or two sentences first, then
passed: true or false."""

def judge(rule, customer, reply):
    prompt = PROMPT.format(question=RULES[rule],
                           policy=POLICY,
                           customer=customer, reply=reply)
    r = client.messages.parse(
        model=JUDGE_MODEL, max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
        output_format=Verdict)
    return r.parsed_output
