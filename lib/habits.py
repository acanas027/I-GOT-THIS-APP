"""Habit streaks and weekly rollups, all derived from the daily log."""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from lib import config as cfg
from lib import storage

TRUE_VALUES = {"1", "1.0", "True", "true", "TRUE"}


def _daily() -> pd.DataFrame:
    df = storage.read("daily")
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df.dropna(subset=["date"]).sort_values("date")


def _truthy(series: pd.Series) -> pd.Series:
    return series.astype(str).isin(TRUE_VALUES)


def streak(habit_key: str, today: date | None = None) -> int:
    """Consecutive days ending today (or yesterday, if today isn't logged yet)."""
    today = today or date.today()
    df = _daily()
    if df.empty or habit_key not in df.columns:
        return 0

    done = set(df.loc[_truthy(df[habit_key]), "date"].dt.date)
    if not done:
        return 0

    cursor = today if today in done else today - timedelta(days=1)
    count = 0
    while cursor in done:
        count += 1
        cursor -= timedelta(days=1)
    return count


def week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def exercise_days_this_week(today: date | None = None) -> int:
    today = today or date.today()
    df = _daily()
    if df.empty:
        return 0
    start = week_start(today)
    mask = (df["date"].dt.date >= start) & (df["date"].dt.date <= today)
    return int(_truthy(df.loc[mask, "exercised"]).sum())


def miles_this_week(today: date | None = None) -> float:
    today = today or date.today()
    df = _daily()
    if df.empty:
        return 0.0
    start = week_start(today)
    mask = (df["date"].dt.date >= start) & (df["date"].dt.date <= today)
    return float(pd.to_numeric(df.loc[mask, "run_miles"], errors="coerce").fillna(0).sum())


def completion_rate(days: int = 30, today: date | None = None) -> dict:
    """Per-habit completion rate over a trailing window."""
    today = today or date.today()
    df = _daily()
    out = {k: 0.0 for k, _ in cfg.DAILY_HABITS}
    if df.empty:
        return out
    start = today - timedelta(days=days - 1)
    sub = df[(df["date"].dt.date >= start) & (df["date"].dt.date <= today)]
    if sub.empty:
        return out
    for key, _ in cfg.DAILY_HABITS:
        if key in sub.columns:
            out[key] = float(_truthy(sub[key]).sum()) / days
    return out


def weekly_checklist_status(today: date | None = None) -> dict:
    """This week's weekly-habit row, if it exists."""
    today = today or date.today()
    start = week_start(today)
    df = storage.read("weekly")
    out = {k: False for k, _ in cfg.WEEKLY_HABITS}
    if df.empty:
        return out
    row = df[df["week_start"].astype(str) == start.isoformat()]
    if row.empty:
        return out
    r = row.iloc[0]
    for key, _ in cfg.WEEKLY_HABITS:
        out[key] = str(r.get(key, "")) in TRUE_VALUES
    return out
