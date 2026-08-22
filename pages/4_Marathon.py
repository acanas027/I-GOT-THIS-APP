from datetime import date

import pandas as pd
import streamlit as st

from lib import config as cfg
from lib import habits, storage, training, ui

ui.apply("Marathon")

today = date.today()
st.title(cfg.MARATHON_NAME)
st.caption(
    f"{cfg.MARATHON_DATE:%B %d, %Y} · {training.weeks_to_race(today)} weeks out · "
    f"you'll be 25"
)

block = training.current_block(today)

# ------------------------------------------------------------------ now
ui.eyebrow("Current block", "health")
if block is None:
    st.info("Outside the plan window. The build starts September 2026.")
else:
    c1, c2, c3 = st.columns(3)
    with c1:
        ui.tile("Block", block["name"], f"through {block['end']:%b %d, %Y}", accent="health")
    with c2:
        ui.progress_tile("Miles this week", habits.miles_this_week(today),
                         block["weekly_miles"], prefix="", accent="health")
    with c3:
        ui.progress_tile("Runs this week", habits.exercise_days_this_week(today),
                         block["runs_per_week"], prefix="", accent="health")

    st.markdown(f"**Focus.** {block['focus']}")
    st.markdown(f"**Body composition.** {block['body_comp']}")

# ------------------------------------------------------------------ plan
ui.eyebrow("The full build", "health")
st.caption(
    "Fourteen months is the advantage: mileage stays low and boring for most of it. "
    "The cut happens in the base phases, when volume is low enough that a deficit is "
    "survivable. Once the build starts, you eat to train — you do not chase 12% body "
    "fat while running 35 miles a week."
)

plan = pd.DataFrame([
    {
        "Block": b["name"],
        "From": b["start"].strftime("%b %Y"),
        "To": b["end"].strftime("%b %Y"),
        "Miles/wk": b["weekly_miles"],
        "Runs/wk": b["runs_per_week"],
        "Long run": b["long_run"],
        "Body comp": b["body_comp"],
    }
    for b in training.BLOCKS
])
st.dataframe(plan, hide_index=True, width="stretch")

st.bar_chart(plan.set_index("Block")[["Miles/wk", "Long run"]])

# ------------------------------------------------------------------ history
ui.eyebrow("Weekly mileage — actual", "health")
daily = storage.read("daily")
if daily.empty:
    st.caption("No runs logged yet.")
else:
    daily["date"] = pd.to_datetime(daily["date"], errors="coerce")
    daily = daily.dropna(subset=["date"])
    daily["run_miles"] = pd.to_numeric(daily["run_miles"], errors="coerce").fillna(0)
    daily["week"] = daily["date"].dt.to_period("W").apply(lambda r: r.start_time.date())
    weekly = daily.groupby("week")["run_miles"].sum().reset_index()
    if weekly["run_miles"].sum() == 0:
        st.caption("No miles logged yet.")
    else:
        st.line_chart(weekly.set_index("week")["run_miles"])

# ------------------------------------------------------------------ targets
ui.eyebrow("Body composition targets", "health")
b1, b2 = st.columns(2)
hist = storage.read("weekly")
hist = hist[hist["weight_kg"].astype(str).str.strip() != ""]
latest_w = pd.to_numeric(hist["weight_kg"], errors="coerce").dropna()
latest_bf = pd.to_numeric(hist["bodyfat_pct"], errors="coerce").dropna()

with b1:
    ui.tile("Weight target", f"{cfg.WEIGHT_TARGET_KG} kg",
            f"latest: {latest_w.iloc[-1]:.1f} kg" if len(latest_w) else "not recorded", accent="health")
with b2:
    ui.tile("Body fat target", f"<{cfg.BODYFAT_TARGET:.0f}%",
            f"latest: {latest_bf.iloc[-1]:.1f}%" if len(latest_bf) else "not recorded", accent="health")

st.caption("Record these on the Weekly review page whenever you want to. "
           "The app never asks for them and never scores you on them.")
