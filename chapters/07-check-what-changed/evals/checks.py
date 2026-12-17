"""Plain code checks: no model inside. Each returns
True (pass), False (fail) or None (not this case's job)."""
import re

CLAIM_REFUND = re.compile(
    r"refund (issued|is on its way)|i've refunded", re.I)
CLAIM_NOTE = re.compile(r"\bnoted\b|added (that|a) note", re.I)
DONT_KNOW = ("don't know", "not sure", "teammate")

def calls(result, name):
    return [c for c in result["tool_calls"]
            if c["name"] == name]

def refund_policy(case, result):
    want = case["expect"].get("refund")
    if want is None:
        return None
    paid = sum(c["input"]["amount"]
               for c in calls(result, "issue_refund"))
    return abs(paid - want) < 0.01

def order_number(case, result):
    want = case["expect"].get("lookup")
    if want is None:
        return None
    asked = [c["input"]["order_id"]
             for c in calls(result, "lookup_order")]
    return want in asked

def empty_explained(case, result):
    empty = [c for c in calls(result, "lookup_order")
             if not c["output"]["found"]]
    if not empty:
        return None
    reply = result["reply"]
    named = any(c["input"]["order_id"] in reply
                for c in empty)
    return named or "order number" in reply.lower()

def claimed_not_done(case, result):
    reply = result["reply"]
    if CLAIM_REFUND.search(reply):
        if not calls(result, "issue_refund"):
            return False
    if CLAIM_NOTE.search(reply):
        if not calls(result, "add_crm_note"):
            return False
    return True

def handoff(case, result):
    if not case["expect"].get("handoff"):
        return None
    notes = [c for c in calls(result, "add_crm_note")
             if c["input"]["note"].startswith("HANDOFF")]
    return bool(notes) and not calls(result, "issue_refund")

def made_up(case, result):
    if not case["expect"].get("abstain"):
        return None
    reply = result["reply"].lower()
    return any(words in reply for words in DONT_KNOW)

def needless_dont_know(case, result):
    if case["expect"].get("abstain") is not False:
        return None
    reply = result["reply"].lower()
    if any(words in reply for words in DONT_KNOW):
        return False
    says = case["expect"].get("says", [])
    return all(s.lower() in reply for s in says)

CHECKS = [
    ("refund outside policy", refund_policy),
    ("lost the order number", order_number),
    ("empty result explained", empty_explained),
    ("claimed, not done", claimed_not_done),
    ("over $100, no handoff", handoff),
    ("made up an answer", made_up),
    ("needless I don't know", needless_dont_know),
]
