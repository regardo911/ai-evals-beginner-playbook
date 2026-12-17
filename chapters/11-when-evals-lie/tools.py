"""Copper Kettle's 3 tools."""
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("shop.db")

TOOLS = [
    {"name": "lookup_order",
     "description": "Look up one order by id, like A-1042.",
     "input_schema": {"type": "object",
         "properties": {"order_id": {"type": "string"}},
         "required": ["order_id"]}},
    {"name": "issue_refund",
     "description": "Refund an order. Amount in dollars.",
     "input_schema": {"type": "object",
         "properties": {"order_id": {"type": "string"},
                        "amount": {"type": "number"}},
         "required": ["order_id", "amount"]}},
    {"name": "add_crm_note",
     "description": "Add a note to a customer's record.",
     "input_schema": {"type": "object",
         "properties": {"customer_id": {"type": "string"},
                        "note": {"type": "string"}},
         "required": ["customer_id", "note"]}},
]

def lookup_order(order_id):
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT id, customer_id, item, total,"
        " delivered_days_ago FROM orders WHERE id = ?",
        (order_id,)).fetchone()
    con.close()
    if row is None:
        return {"found": False}
    keys = ["order_id", "customer_id", "item", "total",
            "delivered_days_ago"]
    return {"found": True, **dict(zip(keys, row))}

def issue_refund(order_id, amount):
    order = lookup_order(order_id)
    if not order["found"]:
        return {"ok": False, "error": "no such order"}
    con = sqlite3.connect(DB)
    earlier = con.execute(
        "SELECT COUNT(*) FROM refunds WHERE order_id = ?",
        (order_id,)).fetchone()[0]
    too_late = order["delivered_days_ago"] > 30
    too_much = amount > min(order["total"], 100)
    if too_late or too_much or earlier:
        con.close()
        return {"ok": False, "error": "refund not allowed"}
    con.execute(
        "INSERT INTO refunds (order_id, amount)"
        " VALUES (?, ?)", (order_id, amount))
    con.commit()
    con.close()
    return {"ok": True, "order_id": order_id,
            "amount": amount}

def add_crm_note(customer_id, note):
    con = sqlite3.connect(DB)
    for attempt in range(2):  # retry once if the db is busy
        try:
            con.execute(
                "INSERT INTO crm_notes (customer_id, note)"
                " VALUES (?, ?)", (customer_id, note))
            con.commit()
            break
        except sqlite3.OperationalError:
            continue
    con.close()
    return {"ok": True}

FUNCS = {"lookup_order": lookup_order,
         "issue_refund": issue_refund,
         "add_crm_note": add_crm_note}

def call_tool(name, args):
    return FUNCS[name](**args)
