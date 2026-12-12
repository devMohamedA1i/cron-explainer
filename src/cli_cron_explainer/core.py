"""Cron expression explanation and next-run calculation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from zoneinfo import ZoneInfo

MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "sept": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}
WEEKDAYS = {"sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6}
FIELD_NAMES = ["minute", "hour", "day of month", "month", "day of week"]
BOUNDS = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 7)]


@dataclass(frozen=True, slots=True)
class CronSchedule:
    minutes: tuple[int, ...]
    hours: tuple[int, ...]
    days_of_month: tuple[int, ...]
    months: tuple[int, ...]
    days_of_week: tuple[int, ...]
    expression: str = ""

    def describe(self):
        return (
            f"At minute {self._list(self.minutes)}, hour {self._list(self.hours)}, "
            f"on day-of-month {self._list(self.days_of_month)}, "
            f"in month {self._list(self.months)}, on day-of-week {self._list(self.days_of_week)}"
        )

    @staticmethod
    def _list(values):
        return " ".join(str(v) for v in values)

    def matches(self, moment):
        cron_weekday = (moment.weekday() + 1) % 7
        dom_match = moment.day in self.days_of_month
        dow_match = cron_weekday in self.days_of_week or (
            cron_weekday == 0 and 7 in self.days_of_week
        )
        dom_restricted = len(self.days_of_month) < 31
        dow_restricted = len(self.days_of_week) < 7
        if dom_restricted and dow_restricted:
            day_match = dom_match or dow_match
        else:
            day_match = dom_match and dow_match
        return (
            moment.minute in self.minutes
            and moment.hour in self.hours
            and moment.month in self.months
            and day_match
        )

    def next_runs(self, after, count=5, timezone_name="UTC"):
        tz = ZoneInfo(timezone_name)
        moment = after.astimezone(tz).replace(second=0, microsecond=0) + timedelta(minutes=1)
        results = []
        limit = moment + timedelta(days=366 * 5)
        while len(results) < count and moment <= limit:
            if self.matches(moment):
                results.append(moment)
            moment += timedelta(minutes=1)
        return results


MONTHS["sept"] = 9


def _parse_value(token, field_index):
    lower = token.lower()
    if field_index == 3 and lower in MONTHS:
        return MONTHS[lower]
    if field_index == 4 and lower in WEEKDAYS:
        return WEEKDAYS[lower]
    return int(token)


def _parse_field(text, field_index):
    low, high = BOUNDS[field_index]
    values = set()
    for part in text.split(","):
        if not part:
            raise ValueError("empty cron field component")
        step = 1
        base = part
        if "/" in part:
            base, step_text = part.split("/", 1)
            step = int(step_text)
            if step < 1:
                raise ValueError("step must be positive")
        if base == "*":
            start, end = low, high
        elif "-" in base:
            start_text, end_text = base.split("-", 1)
            start = _parse_value(start_text, field_index)
            end = _parse_value(end_text, field_index)
        else:
            start = end = _parse_value(base, field_index)
            if "/" in part:
                end = high
        if start < low or end > high or start > end:
            raise ValueError(f"value out of range in {FIELD_NAMES[field_index]}: {part}")
        values.update(range(start, end + 1, step))
    return tuple(sorted(values))


def parse_cron(expression):
    fields = expression.strip().split()
    if len(fields) != 5:
        raise ValueError(
            "cron expression must have five fields: minute hour day-of-month month day-of-week"
        )
    parsed = [_parse_field(field, index) for index, field in enumerate(fields)]
    return CronSchedule(*parsed, expression=expression.strip())


def explain(expression):
    return parse_cron(expression).describe()
