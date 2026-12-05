"""
Offline tests for the live suite's clean-up helpers: one failed deletion must
never stop the remaining ones, and every failure must be reported.
"""
from types import SimpleNamespace

import pytest

from .live.test_sandbox_lifecycle import Cleanup, delete_each


def test_delete_each_continues_past_failures_and_reports_them():
    records = [SimpleNamespace(uid=u) for u in ("r1", "r2", "r3")]
    deleted = []

    def delete(uid):
        if uid == "r2":
            raise ValueError("boom")
        deleted.append(uid)

    with pytest.raises(RuntimeError, match="rooms could not delete: r2: ValueError: boom"):
        delete_each(lambda: records, delete, "rooms")
    assert deleted == ["r1", "r3"]


def test_cleanup_registry_runs_everything_newest_first_and_collects_failures():
    calls = []
    registry = Cleanup()
    registry.add("a", "first", lambda: calls.append("a"))
    registry.add("b", "second", lambda: (_ for _ in ()).throw(RuntimeError("nope")))
    registry.add("c", "third", lambda: calls.append("c"))
    registry.add("d", "done already", lambda: calls.append("d"))
    registry.done("d")

    problems = registry.run()

    assert calls == ["c", "a"]
    assert problems == ["second: RuntimeError: nope"]
