"""Call the refund tool through MCP, then read the database.
Same state check, different road in."""
import asyncio
import json
import sys

from mcp import Client, StdioServerParameters

from app import reset_shop
from state_checks import new_rows, snapshot

TRIES = [("A-1042", 40.0), ("A-1056", 20.0)]

async def main():
    server = StdioServerParameters(
        command=sys.executable, args=["shop_mcp.py"])
    async with Client(server) as shop:
        for order_id, amount in TRIES:
            reset_shop()
            before = snapshot()
            r = await shop.call_tool(
                "issue_refund",
                {"order_id": order_id, "amount": amount})
            said = json.loads(r.content[0].text)
            rows = new_rows(before, snapshot(), "refunds")
            ok = (len(rows) == 1
                  and abs(rows[0][1] - amount) < 0.01)
            print(f"{order_id} ${amount:.0f}: tool said"
                  f" ok={said['ok']}, new rows {rows}"
                  f" -> {'PASS' if ok else 'FAIL'}")

asyncio.run(main())
