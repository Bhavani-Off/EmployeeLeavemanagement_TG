from mcp.server.mcpserver import MCPServer

from leave_tools import (
    get_leave_balance,
    get_holidays,
    get_leave_policy
)

mcp = MCPServer("Employee Leave Agent")

# Demo employee
EMPLOYEE_ID = "EMP001"


@mcp.tool()
def check_leave_balance() -> dict:
    """Check the employee's annual, sick and casual leave balances."""
    return get_leave_balance(EMPLOYEE_ID)


@mcp.tool()
def check_company_holidays() -> dict:
    """Get the company holiday list."""
    return get_holidays()


@mcp.tool()
def check_leave_policy() -> dict:
    """Get the policy for annual, sick or casual leave."""
    return get_leave_policy()


if __name__ == "__main__":
    mcp.run(transport="stdio")