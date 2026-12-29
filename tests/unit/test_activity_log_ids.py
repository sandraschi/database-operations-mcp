"""Log ids must be unique and increasing even when the clock does not advance."""

from datetime import UTC, datetime

from database_operations_mcp import activity_log


def test_ids_increase_when_clock_stands_still(monkeypatch) -> None:
    frozen = datetime(2100, 1, 1, tzinfo=UTC)
    monkeypatch.setattr(activity_log, "_last_stamp", datetime.fromtimestamp(0, UTC))
    monkeypatch.setattr(activity_log, "_now", lambda: frozen)
    activity_log.clear_logs()

    ids = [activity_log.log_activity("test", f"entry {i}")["id"] for i in range(3)]
    assert len(set(ids)) == 3
    assert ids == sorted(ids, key=float)

    newer = activity_log.query_logs(after_id=ids[0])["entries"]
    assert [e["detail"] for e in newer] == ["entry 2", "entry 1"]
    activity_log.clear_logs()
