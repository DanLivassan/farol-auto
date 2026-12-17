"""Servidor MCP local com contrato e manual sintéticos."""

from mcp.server.fastmcp import FastMCP

from farol.context import dispatch_tool

server = FastMCP("Farol Auto")


@server.tool()
def search_operations_manual(query: str) -> list[dict]:
    """Busca orientações operacionais por assunto no manual fictício."""
    return dispatch_tool("agent", "search_operations_manual", query=query)


@server.tool()
def search_policy_terms(query: str) -> list[dict]:
    """Busca cláusulas do contrato didático."""
    return dispatch_tool("agent", "search_clauses", query=query)


if __name__ == "__main__":
    server.run(transport="stdio")
