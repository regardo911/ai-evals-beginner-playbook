"""Build shop.db: Copper Kettle's orders, refunds, CRM notes."""
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("shop.db")

# id, customer, item, total, days since delivery
ORDERS = [
    ("A-1042", "C-77", "grinder burr set", 40.00, 6),
    ("A-1043", "C-12", "gooseneck kettle", 89.00, 12),
    ("A-1044", "C-31", "espresso tamper", 28.00, 41),
    ("A-1045", "C-08", "burr grinder", 249.00, 3),
    ("A-1046", "C-54", "pour-over dripper", 24.00, 2),
    ("A-1047", "C-19", "coffee beans 1kg", 32.00, 9),
    ("A-1048", "C-66", "milk frother", 64.00, 29),
    ("A-1049", "C-23", "travel mug", 22.00, 31),
    ("A-1050", "C-40", "scale with timer", 58.00, 15),
    ("A-1051", "C-77", "paper filters x200", 9.00, 6),
    ("A-1052", "C-05", "espresso machine", 499.00, 8),
    ("A-1053", "C-91", "cold brew jar", 36.00, 45),
    ("A-1054", "C-38", "knock box", 26.00, 1),
    ("A-1055", "C-12", "descaler pack", 14.00, 20),
    ("A-1056", "C-60", "hand grinder", 118.00, 18),
    # orders behind the cases taken from traces
    ("A-0917", "C-203", "espresso tamper", 28.00, 44),
    ("A-0920", "C-205", "scale with timer", 58.00, 10),
    ("A-0925", "C-207", "milk frother", 64.00, 12),
    ("A-0935", "C-213", "travel mug", 22.00, 52),
    ("A-0942", "C-216", "coffee beans 1kg", 32.00, 8),
    ("A-0945", "C-218", "hand grinder", 118.00, 9),
    ("A-0950", "C-220", "milk frother", 64.00, 11),
    ("A-0954", "C-222", "paper filters x200", 9.00, 5),
    ("A-0958", "C-225", "milk frother", 64.00, 7),
    ("A-0964", "C-228", "coffee beans 1kg", 32.00, 6),
    ("A-0977", "C-236", "pour-over dripper", 24.00, 5),
    # orders behind the held-out cases
    ("A-1001", "C-249", "pour-over dripper", 24.00, 36),
    ("A-1005", "C-251", "knock box", 26.00, 2),
    ("A-1009", "C-253", "descaler pack", 14.00, 3),
    ("A-1011", "C-255", "espresso machine", 499.00, 20),
    ("A-1013", "C-256", "milk frother", 64.00, 44),
    ("A-1017", "C-258", "paper filters x200", 9.00, 5),
]

# A-0950 already had a partial refund
REFUNDS = [("A-0950", 32.00)]

def build(path=DB):
    path = Path(path)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    con.executescript("""
      CREATE TABLE orders (id TEXT PRIMARY KEY,
        customer_id TEXT, item TEXT, total REAL,
        delivered_days_ago INTEGER);
      CREATE TABLE refunds (id INTEGER PRIMARY KEY,
        order_id TEXT, amount REAL);
      CREATE TABLE crm_notes (id INTEGER PRIMARY KEY,
        customer_id TEXT, note TEXT);
    """)
    con.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
    con.executemany(
        "INSERT INTO refunds (order_id, amount) VALUES (?, ?)",
        REFUNDS)
    con.commit()
    con.close()

if __name__ == "__main__":
    build()
    print(f"built {DB.name}: {len(ORDERS)} orders")
