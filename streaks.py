"""Pure streak calculations. Dates use Monday as weekday zero."""
from datetime import date, timedelta
from typing import Iterable


def week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def is_due(day: date, frequency: str, weekdays: Iterable[int] | None) -> bool:
    return frequency != "weekdays" or day.weekday() in set(weekdays or [])


def _has_weekly_grace(missed: date, completed: set[date]) -> bool:
    """A grace can cover exactly one missed due date in a calendar week."""
    start = week_start(missed)
    misses = sum(1 for offset in range(7) if start + timedelta(days=offset) <= date.today() and start + timedelta(days=offset) not in completed)
    # The caller supplies due dates separately; this helper is only used with a due-day list below.
    return misses <= 1


def daily_streak(completed_dates: Iterable[date], due_dates: Iterable[date], grace_enabled: bool, today: date) -> tuple[int, int]:
    """Return current and longest streak, with one allowed miss per calendar week.

    A grace miss remains part of a streak but only if it is the sole missed *due* date
    in its Monday-Sunday week. Future dates are never included in the calculation.
    """
    completed = set(completed_dates)
    due = sorted(d for d in due_dates if d <= today)
    if not due:
        return 0, 0
    missed_by_week: dict[date, int] = {}
    for d in due:
        if d not in completed:
            key = week_start(d)
            missed_by_week[key] = missed_by_week.get(key, 0) + 1

    def successful(d: date) -> bool:
        return d in completed or (grace_enabled and missed_by_week.get(week_start(d), 0) <= 1)

    current = 0
    for d in reversed(due):
        if successful(d): current += 1
        else: break
    longest = run = 0
    for d in due:
        if successful(d):
            run += 1
            longest = max(longest, run)
        else: run = 0
    return current, longest


def weekly_streak(completed_dates: Iterable[date], target: int, first_day: date, today: date) -> tuple[int, int]:
    """Streaks for X-times-per-week habits, measured in completed calendar weeks."""
    completed = set(d for d in completed_dates if d <= today)
    first = week_start(first_day)
    last = week_start(today)
    weeks: list[bool] = []
    cur = first
    while cur <= last:
        count = sum(1 for d in completed if cur <= d < cur + timedelta(days=7))
        weeks.append(count >= target)
        cur += timedelta(days=7)
    # This week only counts as current when it has already reached its target.
    current = 0
    for met in reversed(weeks):
        if met: current += 1
        else: break
    longest = run = 0
    for met in weeks:
        if met: run += 1; longest = max(longest, run)
        else: run = 0
    return current, longest
