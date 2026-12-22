"""Refuse queries that change data in tools annotated read-only.

MCP clients may run a read-only tool without asking the user, so the tool itself
has to reject writes. The check leans towards refusing: when quoting or comments
could be read differently by different databases, words inside strings count too.

It looks at the statement, not at what database functions do. A SELECT calling a
function that writes (for example a PostgreSQL user-defined function) passes.
"""

import json
import re
from typing import Any

from database_operations_mcp.database_manager import DatabaseType

_SQL_TYPES = {DatabaseType.SQLITE, DatabaseType.POSTGRESQL, DatabaseType.MYSQL, DatabaseType.DUCKDB}
_QUERY_STARTS = {"select", "with"}
_INFO_STARTS = {"show", "describe", "desc", "explain", "summarize"}

# "replace(" is a plain string function; REPLACE without a bracket is a write.
_WRITES = re.compile(r"\b(insert|update|delete|merge|into|replace(?!\s*\())\b", re.IGNORECASE)
# EXPLAIN ANALYZE runs the statement behind it, so these must not follow it either.
_OTHER_WRITES = re.compile(
    r"\b(create|drop|alter|truncate|copy|call|execute|refresh|attach|detach|export|import|install|load|set)\b",
    re.IGNORECASE,
)
_QUOTED = re.compile(r"'[^']*'|\"[^\"]*\"|`[^`]*`")
# Comments, backslashes, dollar quotes and [names]: databases disagree on where strings end.
_AMBIGUOUS = re.compile(r"--|/\*|#|\\|\$|\[")

_MONGO_READS = {"find", "aggregate"}
_MONGO_WRITE_STAGES = ("$out", "$merge")
_REDIS_READS = {
    "dbsize", "exists", "get", "getrange", "hexists", "hget", "hgetall", "hkeys", "hlen", "hmget", "hvals",
    "info", "keys", "lindex", "llen", "lrange", "mget", "ping", "pttl", "scan", "scard", "sismember", "smembers",
    "srandmember", "strlen", "ttl", "type", "zcard", "zcount", "zrange", "zrank", "zscore",
}  # fmt: skip


def write_refusal(query: str, params: Any, database_type: DatabaseType) -> str | None:
    """Return why this query is refused, or None when it only reads."""
    reason = _refusal_reason(query, params, database_type)
    if reason is None:
        return None
    return f"Refused by a read-only tool: {reason} Use execute_database_write to change data."


def _refusal_reason(query: str, params: Any, database_type: DatabaseType) -> str | None:
    if database_type in _SQL_TYPES:
        return _sql_reason(query)
    if database_type == DatabaseType.MONGODB:
        return _mongo_reason(query, params)
    if database_type == DatabaseType.REDIS:
        command = (query.split() or [""])[0].lower()
        return None if command in _REDIS_READS else f"Redis command '{command}' is not a known read command."
    if database_type == DatabaseType.CHROMADB:
        return None if query.strip().lower().startswith("search") else "only 'search' reads from ChromaDB."
    if database_type == DatabaseType.LANCEDB:
        return None  # the LanceDB connector can only list and search
    return f"reads cannot be told from writes for database type '{database_type}'."


def _sql_reason(query: str) -> str | None:
    text = query.strip()
    if not _AMBIGUOUS.search(text):
        text = _QUOTED.sub("''", text)
    text = text.rstrip("; \t\r\n")
    if ";" in text:
        return "only one statement is allowed."
    match = re.match(r"[a-z]+", text, re.IGNORECASE)
    start = match.group().lower() if match else ""
    if start not in _QUERY_STARTS | _INFO_STARTS:
        return "the query must start with SELECT, WITH, SHOW, DESCRIBE, EXPLAIN or SUMMARIZE."
    found = _WRITES.search(text)
    if found is None and start in _INFO_STARTS:
        found = _OTHER_WRITES.search(text)
    return f"the query contains '{found.group().upper()}'." if found else None


def _mongo_reason(query: str, params: Any) -> str | None:
    # Mirrors the connector: text that is not JSON becomes a find, params override the document.
    try:
        document = json.loads(query)
    except ValueError:
        document = {"operation": "find"}
    if not isinstance(document, dict):
        return "a MongoDB query must be a JSON document."
    if isinstance(params, dict):
        document = {**document, **params}
    operation = document.get("operation")
    if operation not in _MONGO_READS:
        return f"MongoDB operation '{operation}' is not a read."
    pipeline = json.dumps(document.get("pipeline", []), default=str)
    if any(f'"{stage}"' in pipeline for stage in _MONGO_WRITE_STAGES):
        return "the pipeline writes its result ($out or $merge)."
    return None
