"""An AI grader (an LLM judge): one yes/no question per rule."""
import anthropic
from pydantic import BaseModel

from app import POLICY

JUDGE_MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()

class Verdict(BaseModel):
    reason: str
    passed: bool

RULES = {
    "tone": (
        "Is the reply warm and free of blame? Fail it if it "
        "scolds the customer, tells them what they should "
        "have done, or is curt (for example 'Rules are "
        "rules' or a one-word 'No.')."),
    "grounded": (
        "Is every claim about policy, timing, shipping, "
        "warranties or products backed by the POLICY? Facts "
        "about the customer's own order come from tools you "
        "cannot see, so do not fail a reply for those. Fail "
        "it for any other claim the POLICY does not state, "
        "even a likely one."),
}

PROMPT = """You grade one reply from a coffee shop's support
agent. Answer one question about it.

QUESTION: {question}

POLICY:
{policy}

CUSTOMER WROTE: {customer}
AGENT REPLIED: {reply}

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
