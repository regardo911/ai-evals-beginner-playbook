"""Copper Kettle's 3 tools, served over MCP (stdio)."""
from mcp.server import MCPServer

import tools

mcp = MCPServer("shop")

@mcp.tool()
def lookup_order(order_id: str) -> dict:
    """Look up one order by id, like A-1042."""
    return tools.lookup_order(order_id)

@mcp.tool()
def issue_refund(order_id: str, amount: float) -> dict:
    """Refund an order. Amount in dollars."""
    return tools.issue_refund(order_id, amount)

@mcp.tool()
def add_crm_note(customer_id: str, note: str) -> dict:
    """Add a note to a customer's record."""
    return tools.add_crm_note(customer_id, note)

if __name__ == "__main__":
    mcp.run()
