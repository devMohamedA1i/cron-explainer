from datetime import UTC, datetime

import pytest

from cli_cron_explainer import parse_cron
from cli_cron_explainer.cli import main


def test_parse_and_describe():
    schedule = parse_cron("*/15 9-17 * * MON-FRI")
    assert schedule.minutes == (0, 15, 30, 45)
    assert schedule.hours == tuple(range(9, 18))
    assert "minute 0 15 30 45" in schedule.describe()


def test_next_runs():
    schedule = parse_cron("0 12 * * *")
    runs = schedule.next_runs(datetime(2026, 1, 1, tzinfo=UTC), count=2)
    assert [r.day for r in runs] == [1, 2]
    assert runs[0].hour == 12


def test_weekday_or_semantics():
    schedule = parse_cron("0 0 15 * MON")
    # 2026-01-15 is Thursday; day-of-month match should count.
    assert schedule.matches(datetime(2026, 1, 15, tzinfo=UTC))
    # 2026-01-19 is Monday; day-of-week match should count.
    assert schedule.matches(datetime(2026, 1, 19, tzinfo=UTC))


def test_invalid():
    with pytest.raises(ValueError):
        parse_cron("* * * *")
    with pytest.raises(ValueError):
        parse_cron("99 * * * *")


def test_cli_explain(capsys):
    assert main(["explain", "0 9 * * MON", "--next", "1", "--json"]) == 0
    assert '"description"' in capsys.readouterr().out
