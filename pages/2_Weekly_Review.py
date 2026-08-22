from datetime import date, timedelta

import pandas as pd
import streamlit as st

from lib import config as cfg
from lib import finance, habits, storage, training, ui

ui.apply("Weekly review")

st.title("Weekly review")
st.caption("Sunday job. Close the week out, then set one thing to change.")

today = date.today()
default_week = habits.week_start(today)
ws = st.date_input("Week starting (Monday)", value=default_week, format="YYYY-MM-DD")
week_end = ws + timedelta(days=6)

# ------------------------------------------------------------------ rollup
ui.eyebrow(f"Week of {ws:%b %d} – {week_end:%b %d}")

daily = storage.read("daily")
if not daily.empty:
    daily["date"] = pd.to_datetime(daily["date"], errors="coerce")
    week = daily[(daily["date"].dt.date >= ws) & (daily["date"].dt.date <= week_end)]
else:
    week = pd.DataFrame()

logged = len(week)
ex_days = habits.exercise_days_this_week(min(today, week_end))
miles = habits.miles_this_week(min(today, week_end))
targets = training.weekly_targets(week_end)

r1, r2, r3, r4 = st.columns(4)
with r1:
    ui.tile("Days logged", f"{logged}/7", "", "good" if logged >= 6 else "warn")
with r2:
    ui.tile("Exercise days", f"{ex_days}/{cfg.WEEKLY_EXERCISE_TARGET}", "",
            "good" if ex_days >= cfg.WEEKLY_EXERCISE_TARGET else "warn")
with r3:
    ui.tile("Miles", f"{miles:.1f}", f"target {targets['weekly_miles']}",
            "good" if miles >= targets["weekly_miles"] else "warn")
with r4:
    spend = finance.spend_frame()
    if spend.empty:
        wk_spend = 0.0
    else:
        m = (spend["date"].dt.date >= ws) & (spend["date"].dt.date <= week_end)
        wk_spend = float(spend.loc[m, "amount"].sum())
    weekly_budget = finance.budget_for(finance.month_key(week_end))
    wk_target = sum(weekly_budget.values()) * 7 / 30
    ui.tile("Spent", f"${wk_spend:,.0f}", f"~${wk_target:,.0f} pace",
            "good" if wk_spend <= wk_target else "bad")

# ------------------------------------------------------------------ habits
ui.eyebrow("Daily habits this week", "habit")
if week.empty:
    st.caption("No days logged for this week yet.")
else:
    grid = []
    for key, label in cfg.DAILY_HABITS:
        hits = habits._truthy(week[key]).sum() if key in week.columns else 0
        grid.append({"Habit": label, "Days": f"{hits}/7",
                     "Streak": habits.streak(key, today)})
    st.dataframe(pd.DataFrame(grid), hide_index=True, width="stretch")

# ------------------------------------------------------------------ checklist
ui.eyebrow("Weekly checklist", "habit")
existing = storage.read("weekly")
row = existing[existing["week_start"].astype(str) == ws.isoformat()]
prev = row.iloc[0].to_dict() if not row.empty else {}

ccols = st.columns(len(cfg.WEEKLY_HABITS))
checks = {}
for col, (key, label) in zip(ccols, cfg.WEEKLY_HABITS):
    checks[key] = col.checkbox(
        label, value=str(prev.get(key, "")) in habits.TRUE_VALUES, key=f"w_{key}"
    )

ui.eyebrow("Measurements — optional", "health")
st.caption("Enter these only when you feel like it. Nothing in the app requires them, "
           "and no page scores you on them.")
m1, m2 = st.columns(2)
weight = m1.number_input("Weight (kg)", min_value=0.0, step=0.1,
                         value=float(prev.get("weight_kg") or 0) or 0.0)
bf = m2.number_input("Body fat (%)", min_value=0.0, step=0.1,
                     value=float(prev.get("bodyfat_pct") or 0) or 0.0)

note = st.text_area("What slipped, and what changes next week?",
                    value=str(prev.get("note", "") or ""), height=100)

if st.button("Save week", type="primary", width="stretch"):
    storage.replace_where("weekly", "week_start", ws.isoformat(), {
        "week_start": ws.isoformat(),
        **{k: int(v) for k, v in checks.items()},
        "weight_kg": weight or "",
        "bodyfat_pct": bf or "",
        "note": note,
    })
    st.success("Week saved.")
    storage.clear_cache()

# ------------------------------------------------------------------ history
ui.eyebrow("Measurement history", "health")
hist = storage.read("weekly")
hist = hist[(hist["weight_kg"].astype(str) != "") & (hist["weight_kg"].notna())]
if hist.empty:
    st.caption("No measurements recorded.")
else:
    hist = hist.copy()
    hist["weight_kg"] = pd.to_numeric(hist["weight_kg"], errors="coerce")
    hist["bodyfat_pct"] = pd.to_numeric(hist["bodyfat_pct"], errors="coerce")
    st.line_chart(hist.set_index("week_start")[["weight_kg", "bodyfat_pct"]])
