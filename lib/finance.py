"""Finance math: budget burn, balances, and milestone projection."""

from __future__ import annotations

from calendar import monthrange
from datetime import date

import pandas as pd

from lib import config as cfg
from lib import storage


def month_key(d: date) -> str:
    return f"{d.year}-{d.month:02d}"


def budget_for(mkey: str) -> dict:
    """Budget categories for a given month (insurance steps up after the car)."""
    return cfg.BUDGET_POST_CAR if mkey > cfg.CAR_PURCHASE_MONTH else cfg.BUDGET_BASE


def income_for(mkey: str) -> int:
    extra = cfg.EXTRA_THROUGH_DEC if mkey <= cfg.EXTRA_END_MONTH else 0
    return cfg.TAKEHOME + extra


def spend_frame() -> pd.DataFrame:
    df = storage.read("spend")
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    df = df.dropna(subset=["date"])
    df["month"] = df["date"].dt.strftime("%Y-%m")
    return df


def month_spend(mkey: str) -> pd.Series:
    """Total spent per category this month."""
    df = spend_frame()
    budget = budget_for(mkey)
    empty = pd.Series(0.0, index=list(budget.keys()))
    if df.empty:
        return empty
    sub = df[df["month"] == mkey]
    if sub.empty:
        return empty
    totals = sub.groupby("category")["amount"].sum()
    return empty.add(totals, fill_value=0.0).reindex(list(budget.keys())).fillna(0.0)


def pace(mkey: str, today: date) -> dict:
    """Where the month stands: spent, budgeted, and whether pace is sustainable."""
    budget = budget_for(mkey)
    total_budget = sum(budget.values())
    spent = float(month_spend(mkey).sum())

    year, month = int(mkey[:4]), int(mkey[5:])
    days_in_month = monthrange(year, month)[1]
    day = today.day if month_key(today) == mkey else days_in_month
    day = max(day, 1)

    expected = total_budget * (day / days_in_month)
    daily_rate = spent / day
    projected = daily_rate * days_in_month

    return {
        "spent": spent,
        "budget": total_budget,
        "remaining": total_budget - spent,
        "expected_by_now": expected,
        "projected_month_end": projected,
        "days_left": days_in_month - day,
        "daily_allowance": max((total_budget - spent) / max(days_in_month - day, 1), 0),
        "on_track": spent <= expected,
    }


def doordash_earned(mkey: str) -> float:
    df = storage.read("daily")
    if df.empty:
        return 0.0
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["month"] = df["date"].dt.strftime("%Y-%m")
    vals = pd.to_numeric(df.loc[df["month"] == mkey, "doordash_earned"], errors="coerce")
    return float(vals.fillna(0).sum())


def balances(today: date | None = None) -> dict:
    """Current balances = opening + logged adjustments."""
    today = today or date.today()
    bal = dict(cfg.OPENING)
    df = storage.read("balances")
    if df.empty:
        return bal
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    for acct, total in df.groupby("account")["amount"].sum().items():
        if acct == "debt":
            bal["debt"] = max(bal["debt"] - float(total), 0.0)
        elif acct in bal:
            bal[acct] += float(total)
    return bal


def ladder_frame() -> pd.DataFrame:
    """Planned cumulative position at the end of each month."""
    running = dict(cfg.OPENING)
    rows = []
    for mkey, alloc in cfg.LADDER:
        for acct, amt in alloc.items():
            if acct == "debt":
                running["debt"] = max(running["debt"] - amt, 0)
            else:
                running[acct] = running.get(acct, 0) + amt
        rows.append(
            {
                "month": mkey,
                "debt": running["debt"],
                "car": running["car"],
                "efund": running["efund"],
                "invested": running["invested"],
                "allocation": ", ".join(f"{k} ${v:,}" for k, v in alloc.items()),
            }
        )
    return pd.DataFrame(rows)


def plan_position(mkey: str) -> dict | None:
    df = ladder_frame()
    row = df[df["month"] == mkey]
    return None if row.empty else row.iloc[0].to_dict()


def variance(today: date | None = None) -> dict:
    """Actual balances vs where the ladder says they should be."""
    today = today or date.today()
    mkey = month_key(today)
    plan = plan_position(mkey)
    actual = balances(today)
    if plan is None:
        return {"in_plan_window": False, "actual": actual}

    out = {"in_plan_window": True, "actual": actual, "plan": plan, "delta": {}}
    for acct in ("debt", "car", "efund", "invested"):
        if acct == "debt":
            out["delta"][acct] = plan[acct] - actual[acct]   # positive = ahead
        else:
            out["delta"][acct] = actual[acct] - plan[acct]
    return out
