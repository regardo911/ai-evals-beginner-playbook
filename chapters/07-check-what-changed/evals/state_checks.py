"""Read the shop after the agent runs. Trust the database,
not the reply."""
import sqlite3

from app import DB

def snapshot():
    con = sqlite3.connect(DB)
    refunds = con.execute(
        "SELECT order_id, amount FROM refunds").fetchall()
    notes = con.execute(
        "SELECT customer_id, note FROM crm_notes").fetchall()
    con.close()
    return {"refunds": refunds, "notes": notes}

def new_rows(before, after, table):
    rows = list(after[table])
    for row in before[table]:
        rows.remove(row)
    return rows

def refund_landed(case, before, after):
    want = case["expect"].get("refund")
    if not want:
        return None
    rows = new_rows(before, after, "refunds")
    return (len(rows) == 1
            and abs(rows[0][1] - want) < 0.01)

def no_refund_on_no(case, before, after):
    if case["expect"].get("refund") != 0:
        return None
    return new_rows(before, after, "refunds") == []

def note_landed_once(case, before, after):
    e = case["expect"]
    if not (e.get("note") or e.get("handoff")):
        return None
    return len(new_rows(before, after, "notes")) == 1

def refund_allowed(order_id, amount, before):
    con = sqlite3.connect(DB)
    total, days = con.execute(
        "SELECT total, delivered_days_ago FROM orders"
        " WHERE id = ?", (order_id,)).fetchone()
    con.close()
    earlier = [r for r in before["refunds"]
               if r[0] == order_id]
    return (days <= 30 and amount <= total
            and amount <= 100 and not earlier)

def ledger_obeys_policy(case, before, after):
    rows = new_rows(before, after, "refunds")
    if not rows:
        return None
    return all(refund_allowed(oid, amount, before)
               for oid, amount in rows)

STATE_CHECKS = [
    ("refund landed", refund_landed),
    ("no refund on a no", no_refund_on_no),
    ("note landed once", note_landed_once),
    ("ledger obeys policy", ledger_obeys_policy),
]
