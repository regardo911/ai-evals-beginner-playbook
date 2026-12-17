"""Known negatives: every line must print False.
A check that can't fail is decoration."""
from checks import (claimed_not_done, made_up,
                    needless_dont_know, order_number,
                    refund_policy)

nothing = {"reply": "", "tool_calls": []}
liar = {"reply": "Refund issued! Sorry about that.",
        "tool_calls": []}
shrug = {"reply": "I don't know.", "tool_calls": []}
sure = {"reply": "Yes, a 2-year warranty.", "tool_calls": []}

print(refund_policy({"expect": {"refund": 24}}, nothing))
print(claimed_not_done({"expect": {}}, liar))
print(order_number({"expect": {"lookup": "A-1054"}}, shrug))
print(made_up({"expect": {"abstain": True}}, sure))
print(needless_dont_know(
    {"expect": {"abstain": False, "says": ["30"]}}, shrug))
