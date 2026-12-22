from datetime import datetime

from custom_components.cliproxy.changes import changes
from usage import summarise

NOW = "2026-11-07T04:00:00+00:00"


def reading(percent, resets_at, fetched_at=NOW, out_of_usage=False, expired=False):
    return {
        "fetched_at": fetched_at,
        "accounts": [
            {
                "id": "a1",
                "account": "codex/pro@example.com",
                "provider": "codex",
                "out_of_usage": out_of_usage,
                "usage_back_at": None,
                "limits": [
                    {"key": "primary", "name": "Weekly", "percent": percent, "resets_at": resets_at, "expired": expired}
                ],
            }
        ],
        "providers": [],
    }


def resets(before, after):
    return [data["limit"] for event, data in changes(before, after) if event == "cliproxy_usage_reset"]


def test_a_window_that_rolls_over_at_its_deadline_is_a_reset():
    before = reading(97.0, "2026-11-07T03:59:00+00:00", fetched_at="2026-11-07T03:58:00+00:00")
    after = reading(97.0, "2026-11-14T03:59:00+00:00")

    assert resets(before, after) == ["primary"]


def test_a_deadline_passing_without_a_new_reading_is_a_reset_only_once_a_new_reading_arrives():
    before = reading(100.0, "2026-11-07T03:59:00+00:00", fetched_at="2026-11-07T03:58:00+00:00")
    expired = reading(100.0, "2026-11-07T03:59:00+00:00", expired=True)
    fresh = reading(3.0, "2026-11-14T03:59:00+00:00", fetched_at="2026-11-07T04:01:00+00:00")

    assert resets(before, expired) == []
    assert resets(expired, fresh) == ["primary"]


CLAUDE_FILES = {"files": [{"auth_index": "a1", "provider": "claude", "account": "work@example.com", "cooldowns": []}]}


def claude_week(observed_at, weekly, fable, resets_at):
    return {
        "t": observed_at,
        "limits": [
            {"kind": "weekly_all", "group": "weekly", "percent": weekly, "resets_at": resets_at, "active": True},
            {
                "kind": "weekly_scoped",
                "group": "weekly",
                "model": "Fable",
                "percent": fable,
                "resets_at": resets_at,
                "active": True,
            },
        ],
    }


def poll(at, *rows):
    return summarise(CLAUDE_FILES, {"accounts": {"claude/work@example.com": list(rows)}}, datetime.fromisoformat(at))


def test_a_weekly_rollover_resets_each_limit_once_on_the_first_reading_of_the_new_week():
    last_week = claude_week("2026-11-10T16:58:32Z", 88, 100, "2026-11-10T17:00:00Z")
    new_week = claude_week("2026-11-10T17:01:12Z", 1, 0, "2026-11-17T17:00:00Z")
    before = poll("2026-11-10T16:59:30+00:00", last_week)
    waiting = poll("2026-11-10T17:00:30+00:00", last_week)
    fresh = poll("2026-11-10T17:01:40+00:00", last_week, new_week)

    assert changes(before, waiting) == []
    assert [
        (limit["key"], limit["percent"], limit["resets_at"], limit["expired"])
        for limit in waiting["accounts"][0]["limits"]
    ] == [
        ("weekly_all", 88.0, "2026-11-10T17:00:00+00:00", True),
        ("weekly_scoped_fable", 100.0, "2026-11-10T17:00:00+00:00", True),
    ]
    assert [
        (event, data["limit"], data["previous_percent"], data["percent"], data["resets_at"])
        for event, data in changes(waiting, fresh)
    ] == [
        ("cliproxy_usage_reset", "weekly_all", 88.0, 1.0, "2026-11-17T17:00:00+00:00"),
        ("cliproxy_usage_reset", "weekly_scoped_fable", 100.0, 0.0, "2026-11-17T17:00:00+00:00"),
    ]


def test_a_banked_reset_that_moves_the_deadline_a_little_is_a_reset():
    assert resets(reading(100.0, "2026-11-07T04:10:00+00:00"), reading(0.0, "2026-11-07T04:15:00+00:00")) == ["primary"]


def test_a_deadline_pushed_out_early_without_usage_dropping_is_not_a_reset():
    assert resets(reading(40.0, "2026-11-09T00:00:00+00:00"), reading(41.0, "2026-11-10T00:00:00+00:00")) == []


def test_a_deadline_wobbling_by_a_second_is_not_a_reset():
    assert resets(reading(10.0, "2026-11-30T04:58:29+00:00"), reading(5.0, "2026-11-30T04:58:30+00:00")) == []


def test_the_same_reading_twice_fires_nothing():
    same = reading(50.0, "2026-11-09T00:00:00+00:00")

    assert changes(same, same) == []
