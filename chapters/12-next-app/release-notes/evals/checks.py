"""Plain code checks: no model inside. Each returns
True (pass), False (fail) or None (not this case's job).
Write one per failure type a rule can catch."""
import re

TICKET = re.compile(r"\b[A-Z]{2,}-\d+\b")

def no_ticket_ids(case, result):
    return not TICKET.search(result["reply"])

def mentions(case, result):
    want = case["expect"].get("mentions")
    if not want:
        return None
    reply = result["reply"].lower()
    return all(w.lower() in reply for w in want)

def leaves_out(case, result):
    skip = case["expect"].get("leaves_out")
    if not skip:
        return None
    reply = result["reply"].lower()
    return not any(w.lower() in reply for w in skip)

def short_enough(case, result):
    return len(result["reply"].split()) <= 80

CHECKS = [
    ("ticket id leaked", no_ticket_ids),
    ("change left out", mentions),
    ("internal change shown", leaves_out),
    ("too long", short_enough),
]
