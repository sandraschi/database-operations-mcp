"""Read-only tools must not be able to change data (fleet BUG-114)."""

import json
import sqlite3

import pytest
from fastmcp import Client

import database_operations_mcp.tools.db_atomic  # noqa: F401  # registers the tools
from database_operations_mcp.config.mcp_config import mcp
from database_operations_mcp.database_manager import DatabaseType, db_manager
from database_operations_mcp.services.database.connectors.sqlite_connector import SQLiteConnector
from database_operations_mcp.tools._read_only_guard import write_refusal

SQL_TYPES = [DatabaseType.SQLITE, DatabaseType.POSTGRESQL, DatabaseType.MYSQL, DatabaseType.DUCKDB]

READS = [
    "SELECT * FROM t",
    "  select a from t;  ",
    "SELECT replace(a, 'x', 'y') FROM t",
    "SELECT * FROM log WHERE action = 'delete' OR note = 'a; b'",
    "SELECT updated_at, deleted FROM t",
    'SELECT "update" FROM t',
    "WITH x AS (SELECT 1) SELECT * FROM x",
    "EXPLAIN SELECT * FROM t",
    "SELECT 1 -- a note",
]

WRITES = [
    "DELETE FROM t",
    "DELETE FROM t WHERE 1=1 /* no limit */",
    "/* x */ DELETE FROM t",
    "SELECT 1; DELETE FROM t",
    "SELECT 1; -- x\nDROP TABLE t",
    "WITH x AS (SELECT 1) DELETE FROM t",
    "WITH x AS (DELETE FROM t RETURNING *) SELECT * FROM x",
    "WITH x AS (SELECT 1 AS [a'b]) DELETE FROM t WHERE a = 'x'",
    "SELECT * INTO copy_t FROM t",
    "SELECT '\\' ' INTO OUTFILE 'x'",
    "SELECT 1--1 INTO OUTFILE 'x'",
    "SELECT 1 /*! INTO OUTFILE 'x' */",
    "SELECT 1 -- it's\n INTO OUTFILE 'x'",
    "EXPLAIN ANALYZE UPDATE t SET a = 1",
    "EXPLAIN ANALYZE CREATE TABLE x AS SELECT 1",
    "REPLACE INTO t VALUES (1)",
    "PRAGMA user_version = 5",
    "DROP TABLE t",
    "",
]


@pytest.mark.parametrize("database_type", SQL_TYPES)
@pytest.mark.parametrize("query", READS)
def test_sql_reads_pass(query, database_type):
    assert write_refusal(query, None, database_type) is None


@pytest.mark.parametrize("database_type", SQL_TYPES)
@pytest.mark.parametrize("query", WRITES)
def test_sql_writes_are_refused(query, database_type):
    assert write_refusal(query, None, database_type)


@pytest.mark.parametrize(
    ("database_type", "query", "params", "allowed"),
    [
        (DatabaseType.REDIS, "GET key", None, True),
        (DatabaseType.REDIS, "FLUSHALL", None, False),
        (DatabaseType.REDIS, "set key 1", None, False),
        (DatabaseType.MONGODB, "{}", {"operation": "find"}, True),
        (DatabaseType.MONGODB, '{"operation": "find"}', {"operation": "delete_one"}, False),
        (DatabaseType.MONGODB, '{"operation": "insert_one", "document": {}}', None, False),
        (DatabaseType.MONGODB, '{"operation": "aggregate", "pipeline": [{"$match": {}}]}', None, True),
        (DatabaseType.MONGODB, '{"operation": "aggregate", "pipeline": [{"$out": "x"}]}', None, False),
        (DatabaseType.CHROMADB, "search", None, True),
        (DatabaseType.CHROMADB, "delete", None, False),
        (DatabaseType.LANCEDB, "list", None, True),
    ],
)
def test_other_databases(database_type, query, params, allowed):
    assert (write_refusal(query, params, database_type) is None) is allowed


@pytest.fixture
def table(tmp_path):
    """A registered SQLite connection with one row; yields a row counter."""
    path = tmp_path / "t.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE t (a)")
        db.execute("INSERT INTO t VALUES (1)")
    connector = SQLiteConnector({"database_path": str(path)})
    db_manager.connectors["guard_test"] = connector

    def count():
        with sqlite3.connect(path) as db:
            return db.execute("SELECT COUNT(*) FROM t").fetchone()[0]

    yield count
    db_manager.connectors.pop("guard_test")
    if connector.connection:
        connector.connection.close()


async def _call(tool, **arguments):
    async with Client(mcp) as client:
        result = await client.call_tool(tool, {"connection_name": "guard_test", **arguments})
        return result.data if isinstance(result.data, dict) else json.loads(result.content[0].text)


@pytest.mark.parametrize("tool", ["execute_database_query", "export_database_query_results"])
async def test_delete_through_the_tool_changes_nothing(table, tool):
    result = await _call(tool, query="DELETE FROM t WHERE 1=1 /* no limit */")
    assert result["success"] is False
    assert "execute_database_write" in result["error"]
    assert table() == 1


async def test_select_through_the_tool_works(table):
    result = await _call("execute_database_query", query="SELECT a FROM t")
    assert result["success"] is True
    assert result["result"]["rows"] == [{"a": 1}]


async def test_failed_query_is_not_reported_as_success(table):
    result = await _call("execute_database_query", query="SELECT a FROM missing_table")
    assert result["success"] is False
    assert "missing_table" in result["error"]


async def test_sample_refuses_sql_in_the_table_name(table):
    assert (await _call("quick_table_data_sample", table_name="t"))["success"] is True
    result = await _call("quick_table_data_sample", table_name="t; DELETE FROM t; SELECT 1")
    assert result["success"] is False
    assert table() == 1


async def test_file_writing_export_is_not_flagged_read_only():
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    assert tools["execute_database_query"].annotations.readOnlyHint is True
    assert tools["export_database_query_results"].annotations.readOnlyHint is False
