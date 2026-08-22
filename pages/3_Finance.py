from datetime import date

import pandas as pd
import streamlit as st

from lib import config as cfg
from lib import finance, storage, ui

ui.apply("Finance")

st.title("Finance")

today = date.today()
mkey = st.selectbox(
    "Month", [m for m, _ in cfg.LADDER],
    index=max([i for i, (m, _) in enumerate(cfg.LADDER) if m <= finance.month_key(today)]
              or [0]),
)
budget = finance.budget_for(mkey)

# ------------------------------------------------------------------ pace
p = finance.pace(mkey, today)
ui.eyebrow(f"{mkey} — pace", "money")
c1, c2, c3, c4 = st.columns(4)
with c1:
    ui.tile("Income", f"${finance.income_for(mkey):,}",
            "salary" + (" + extra" if mkey <= cfg.EXTRA_END_MONTH else ""))
with c2:
    ui.progress_tile("Spent", p["spent"], p["budget"],
                     "good" if p["on_track"] else "bad")
with c3:
    ui.tile("Surplus if on budget",
            f"${finance.income_for(mkey) - p['budget']:,.0f}", "to goals")
with c4:
    ui.progress_tile("DoorDash", finance.doordash_earned(mkey),
                     cfg.DOORDASH_REQUIRED_MONTHLY,
                     "good" if finance.doordash_earned(mkey) >= cfg.DOORDASH_REQUIRED_MONTHLY
                     else "warn")

# ------------------------------------------------------------------ categories
ui.eyebrow("By category", "money")
spent = finance.month_spend(mkey)
cat = pd.DataFrame({
    "Category": list(budget.keys()),
    "Budget": [budget[k] for k in budget],
    "Spent": [spent.get(k, 0.0) for k in budget],
})
cat["Left"] = cat["Budget"] - cat["Spent"]
cat["Used"] = (cat["Spent"] / cat["Budget"]).clip(upper=1.5)

st.dataframe(
    cat,
    hide_index=True,
    width="stretch",
    column_config={
        "Budget": st.column_config.NumberColumn(format="$%d"),
        "Spent": st.column_config.NumberColumn(format="$%.0f"),
        "Left": st.column_config.NumberColumn(format="$%.0f"),
        "Used": st.column_config.ProgressColumn(min_value=0, max_value=1.5, format="%.0f%%"),
    },
)

over = cat[cat["Left"] < 0]
if not over.empty:
    st.error("Over budget: " + ", ".join(
        f"{r.Category} by ${abs(r.Left):,.0f}" for r in over.itertuples()))

# ------------------------------------------------------------------ ladder
ui.eyebrow("Milestone ladder", "money")
st.caption("Planned end-of-month position. Debt falls to zero, then the car, then "
           "the security fund, then investing.")

ladder = finance.ladder_frame()
st.dataframe(
    ladder.rename(columns={
        "month": "Month", "debt": "Debt", "car": "Car fund",
        "efund": "Security fund", "invested": "Invested",
        "allocation": "This month's allocation",
    }),
    hide_index=True,
    width="stretch",
    column_config={
        "Debt": st.column_config.NumberColumn(format="$%d"),
        "Car fund": st.column_config.NumberColumn(format="$%d"),
        "Security fund": st.column_config.NumberColumn(format="$%d"),
        "Invested": st.column_config.NumberColumn(format="$%d"),
    },
)

st.line_chart(ladder.set_index("month")[["car", "efund", "invested"]])

# ------------------------------------------------------------------ actuals
ui.eyebrow("Record a balance change", "money")
st.caption("Log a debt payment, a transfer to savings, or a brokerage deposit. "
           "Balances on the dashboard are the sum of these plus your opening position.")

a1, a2, a3 = st.columns([1, 1, 2])
acct = a1.selectbox("Account", ["debt", "car", "efund", "invested"])
amount = a2.number_input("Amount ($)", min_value=0.0, step=25.0)
bnote = a3.text_input("Note", placeholder="optional")

if st.button("Record", type="primary"):
    if amount <= 0:
        st.warning("Enter an amount above zero.")
    else:
        storage.append("balances", {
            "date": today.isoformat(), "account": acct,
            "amount": amount, "note": bnote,
        })
        st.success(
            f"Recorded ${amount:,.0f} "
            + ("against debt." if acct == "debt" else f"into {acct}.")
        )
        storage.clear_cache()

bal_df = storage.read("balances")
if not bal_df.empty:
    st.dataframe(bal_df.tail(15), hide_index=True, width="stretch")

# ------------------------------------------------------------------ reality
ui.eyebrow("The margin", "warn")
st.caption(
    f"The plan needs roughly ${cfg.DOORDASH_REQUIRED_MONTHLY}/month from DoorDash for "
    "twelve straight months to close the gap between salary surplus and the "
    "$45,000 of total obligations. That is the single most fragile assumption here. "
    "If a month goes badly, the cheapest thing to deprioritize is debt — it carries "
    "no interest, so delay costs nothing but time."
)
