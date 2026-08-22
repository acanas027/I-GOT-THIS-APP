from datetime import date

import pandas as pd
import streamlit as st

from lib import config as cfg
from lib import finance, storage, training, ui

ui.apply("Daily check-in")

st.title("Daily check-in")
st.caption("One screen, once a day. Everything else in this app is derived from it.")

log_date = st.date_input("Date", value=date.today(), format="YYYY-MM-DD")
mkey = finance.month_key(log_date)
budget = finance.budget_for(mkey)
already = storage.has_row("daily", "date", log_date.isoformat())

if already:
    st.info("Today is already logged. Submitting again will overwrite the habit row; "
            "spending lines are always added, never replaced.")

# ---------------------------------------------------------------- spending
ui.eyebrow("Spending", "money")
st.caption("Leave amounts at zero if you spent nothing. Add up to four lines.")

spend_rows = []
for i in range(4):
    c1, c2, c3 = st.columns([2, 1, 2])
    cat = c1.selectbox(
        "Category", list(budget.keys()), key=f"cat{i}",
        label_visibility="collapsed" if i else "visible",
    )
    amt = c2.number_input(
        "Amount", min_value=0.0, step=1.0, value=0.0, key=f"amt{i}",
        label_visibility="collapsed" if i else "visible",
    )
    note = c3.text_input(
        "Note", key=f"note{i}", placeholder="optional",
        label_visibility="collapsed" if i else "visible",
    )
    spend_rows.append((cat, amt, note))

# ---------------------------------------------------------------- habits
ui.eyebrow("Daily habits", "habit")
habit_cols = st.columns(len(cfg.DAILY_HABITS))
habit_vals = {}
for col, (key, label) in zip(habit_cols, cfg.DAILY_HABITS):
    habit_vals[key] = col.checkbox(label, key=f"h_{key}")

# ---------------------------------------------------------------- training
ui.eyebrow("Training", "health")
targets = training.weekly_targets(log_date)
st.caption(f"{targets['block']} · target {targets['weekly_miles']} mi/week "
           f"across {targets['runs_per_week']} runs")

t1, t2, t3 = st.columns(3)
exercised = t1.checkbox("Trained today")
run_miles = t2.number_input("Miles run", min_value=0.0, step=0.5, value=0.0)
dd = t3.number_input("DoorDash earned ($)", min_value=0.0, step=5.0, value=0.0)

day_note = st.text_input("Note for the day", placeholder="optional")

# ---------------------------------------------------------------- submit
if st.button("Save check-in", type="primary", width="stretch"):
    for cat, amt, note in spend_rows:
        if amt > 0:
            storage.append("spend", {
                "date": log_date.isoformat(),
                "category": cat,
                "amount": amt,
                "note": note,
            })

    storage.replace_where("daily", "date", log_date.isoformat(), {
        "date": log_date.isoformat(),
        **{k: int(v) for k, v in habit_vals.items()},
        "exercised": int(exercised),
        "run_miles": run_miles,
        "doordash_earned": dd,
        "note": day_note,
    })

    st.success("Saved.")
    storage.clear_cache()

    p = finance.pace(mkey, log_date)
    st.markdown(
        f"**${p['remaining']:,.0f} left this month** · "
        f"${p['daily_allowance']:,.0f}/day for the remaining {p['days_left']} days"
    )

# ---------------------------------------------------------------- context
ui.eyebrow("Last seven days", "habit")
daily = storage.read("daily")
if daily.empty:
    st.caption("Nothing logged yet.")
else:
    daily["date"] = pd.to_datetime(daily["date"], errors="coerce")
    recent = daily.dropna(subset=["date"]).sort_values("date").tail(7)
    show = recent.copy()
    show["date"] = show["date"].dt.strftime("%a %m-%d")
    cols = ["date"] + [k for k, _ in cfg.DAILY_HABITS] + ["exercised", "run_miles"]
    for c in cols[1:-1]:
        show[c] = show[c].apply(lambda v: "●" if str(v) in ("1", "True", "1.0") else "○")
    st.dataframe(show[cols], hide_index=True, width="stretch")
