from datetime import date

import streamlit as st

from lib import config as cfg
from lib import finance, habits, storage, training, ui

ui.apply("Dashboard")

today = date.today()
mkey = finance.month_key(today)

st.title(f"{cfg.OWNER} — the board")

days_to_race = (cfg.MARATHON_DATE - today).days
days_to_goal = (cfg.PLAN_END - today).days
st.caption(
    f"{days_to_goal} days to the September 2027 financial target · "
    f"{days_to_race} days to {cfg.MARATHON_NAME} · "
    f"storage: {storage.backend_name()}"
)

# ------------------------------------------------------------------ money
ui.eyebrow("Net position", "money")
bal = finance.balances(today)
var = finance.variance(today)

c1, c2, c3, c4 = st.columns(4)


def _status(acct: str) -> str:
    if not var.get("in_plan_window"):
        return ""
    d = var["delta"].get(acct, 0)
    return "good" if d >= 0 else ("warn" if d > -1000 else "bad")


with c1:
    paid = cfg.OPENING["debt"] - bal["debt"]
    ui.progress_tile("Debt cleared", paid, cfg.TARGETS["debt"], _status("debt"))
with c2:
    ui.progress_tile("Car fund", bal["car"], cfg.TARGETS["car"], _status("car"))
with c3:
    ui.progress_tile("Security fund", bal["efund"], cfg.TARGETS["efund"], _status("efund"))
with c4:
    ui.progress_tile("Invested", bal["invested"], cfg.TARGETS["invested"], _status("invested"))

if var.get("in_plan_window"):
    behind = {k: v for k, v in var["delta"].items() if v < -50}
    if behind:
        worst = min(behind, key=behind.get)
        st.warning(
            f"Behind plan on **{worst}** by ${abs(behind[worst]):,.0f}. "
            f"The ladder assumes ${cfg.DOORDASH_REQUIRED_MONTHLY}/month from DoorDash — "
            "check the Finance page for the recovery number."
        )

# ------------------------------------------------------------------ budget
ui.eyebrow(f"Budget — {mkey}", "money")
p = finance.pace(mkey, today)
dd_earned = finance.doordash_earned(mkey)

b1, b2, b3, b4 = st.columns(4)
with b1:
    ui.progress_tile("Spent this month", p["spent"], p["budget"],
                     "good" if p["on_track"] else "bad")
with b2:
    ui.tile("Left to spend", f"${p['remaining']:,.0f}",
            f"${p['daily_allowance']:,.0f}/day for {p['days_left']} days",
            "good" if p["remaining"] > 0 else "bad")
with b3:
    ui.tile("Projected month end", f"${p['projected_month_end']:,.0f}",
            f"budget ${p['budget']:,.0f}",
            "good" if p["projected_month_end"] <= p["budget"] else "bad")
with b4:
    ui.progress_tile("DoorDash this month", dd_earned,
                     cfg.DOORDASH_REQUIRED_MONTHLY,
                     "good" if dd_earned >= cfg.DOORDASH_REQUIRED_MONTHLY else "warn")

# ------------------------------------------------------------------ habits
ui.eyebrow("Daily habits — current streaks", "habit")
hcols = st.columns(len(cfg.DAILY_HABITS))
rates = habits.completion_rate(30, today)
for col, (key, label) in zip(hcols, cfg.DAILY_HABITS):
    s = habits.streak(key, today)
    with col:
        ui.tile(label, f"{s}",
                f"day streak · {rates[key]*100:.0f}% of last 30",
                accent="habit" if s >= 1 else "bad")

# ------------------------------------------------------------------ training
ui.eyebrow("Training", "health")
t = training.weekly_targets(today)
done = habits.exercise_days_this_week(today)
miles = habits.miles_this_week(today)

t1, t2, t3 = st.columns(3)
with t1:
    ui.tile("Current block", t["block"],
            f"{training.weeks_to_race(today)} weeks to race", accent="health")
with t2:
    ui.progress_tile("Exercise days this week", done, cfg.WEEKLY_EXERCISE_TARGET,
                     prefix="", accent="health")
with t3:
    ui.progress_tile("Miles this week", miles, t["weekly_miles"],
                     prefix="", accent="health")

# ------------------------------------------------------------------ weekly
ui.eyebrow("Weekly checklist", "habit")
status = habits.weekly_checklist_status(today)
wcols = st.columns(len(cfg.WEEKLY_HABITS))
for col, (key, label) in zip(wcols, cfg.WEEKLY_HABITS):
    with col:
        ui.tile(label, "Done" if status[key] else "Open", "",
                accent="habit" if status[key] else "")

st.markdown("---")
st.caption("Log the day on **Daily check-in**. Everything above updates from it.")
