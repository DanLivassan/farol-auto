"""Ferramentas de contexto de somente leitura e memória registrada pelo atendente."""

import asyncio
import re
import sqlite3
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from farol.lab import ROOT, load_claims, load_json, search_clauses


def _terms(text):
    normalized = unicodedata.normalize("NFKD", text.casefold())
    return set(
        re.findall(r"\w+", "".join(ch for ch in normalized if not unicodedata.combining(ch)))
    )


def search_manual(query: str) -> list[dict]:
    terms = _terms(query)
    matches = [
        (len(terms & _terms(f"{entry['title']} {entry['text']}")), entry)
        for entry in load_json("operations_manual.json")
    ]
    return [entry for score, entry in sorted(matches, key=lambda pair: -pair[0])[:3] if score]


def get_claim(claim_id):
    for claim in load_claims() + load_claims("teste"):
        if claim["id"] == claim_id:
            return claim
    raise KeyError(claim_id)


async def query_mcp(tool_name, query=None):
    """Fala MCP por stdio com um processo descartável."""
    server = StdioServerParameters(
        command=sys.executable, args=["-m", "farol.mcp_server"], cwd=str(ROOT)
    )
    async with asyncio.timeout(15), stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            if query is None:
                return [tool.name for tool in (await session.list_tools()).tools]
            result = await session.call_tool(tool_name, {"query": query})
            if result.isError or result.structuredContent is None:
                raise RuntimeError("A ferramenta MCP não retornou conteúdo estruturado.")
            return result.structuredContent["result"]


def retrieve_for_claim(claim):
    query = " ".join((claim["evento"]["tipo"].replace("_", " "), claim["evento"]["relato"]))
    # O kernel do Jupyter já executa um loop asyncio na thread principal.
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(asyncio.run, query_mcp("search_operations_manual", query)).result()


READ_TOOLS = {
    "search_clauses": search_clauses,
    "search_operations_manual": search_manual,
}


def dispatch_tool(role, tool_name, *, query):
    if role not in {"agent", "operator"} or tool_name not in READ_TOOLS:
        raise PermissionError("A política local negou o acesso à ferramenta.")
    if not isinstance(query, str) or not 1 <= len(query.strip()) <= 500:
        raise ValueError("Forneça uma consulta de 1 a 500 caracteres.")
    return READ_TOOLS[tool_name](query)


class HandlerMemory:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS handler_notes "
                "(customer_id TEXT PRIMARY KEY, note TEXT NOT NULL)"
            )

    def remember(self, customer_id, note):
        if not 1 <= len(note.strip()) <= 500:
            raise ValueError("A anotação deve ter de 1 a 500 caracteres.")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "INSERT INTO handler_notes VALUES (?, ?) "
                "ON CONFLICT(customer_id) DO UPDATE SET note=excluded.note",
                (customer_id, note.strip()),
            )

    def recall(self, customer_id):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute(
                "SELECT note FROM handler_notes WHERE customer_id=?", (customer_id,)
            ).fetchone()
        return row[0] if row else None
