# ask_first.py
from typing import Annotated

from pydantic import BaseModel, Field

from mcp.server import MCPServer
from mcp.server.mcpserver import Elicit, Resolve
from mcp.types import ToolAnnotations

mcp = MCPServer("crm")
CUSTOMERS = {1: "Ada", 2: "Bo"}  # stands in for your customers table


class Confirm(BaseModel):
    yes: bool = Field(description="Delete this customer?")


async def ask_first(customer_id: int) -> Confirm | Elicit[Confirm]:
    if customer_id not in CUSTOMERS:
        return Confirm(yes=False)
    return Elicit(f"Delete {CUSTOMERS[customer_id]}? This cannot be undone.", Confirm)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
async def count_customers() -> int:
    """Count the customers."""
    return len(CUSTOMERS)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
async def delete_customer(customer_id: int, answer: Annotated[Confirm, Resolve(ask_first)]) -> str:
    """Delete a customer. The person is asked to confirm first."""
    if not answer.yes:
        return "Nothing deleted."
    return f"Deleted {CUSTOMERS.pop(customer_id)}."


if __name__ == "__main__":
    mcp.run()
