"""Single source of truth for goals, budget, and the milestone ladder.

Edit values here; every page reads from this module.
"""

from datetime import date

# ---------------------------------------------------------------- identity
OWNER = "Andres"
BIRTHDAY = date(2002, 7, 3)          # turns 25 on 2027-07-03
PLAN_START = date(2026, 9, 1)
PLAN_END = date(2027, 9, 30)

# ---------------------------------------------------------------- budget
# Categories exactly as tracked. "doordash_cost" is the cost of dashing
# (gas/wear attributable to delivery), NOT ordering food.
BUDGET_BASE = {
    "Aparta": 1000,
    "Comida": 400,
    "Gas": 300,
    "Dates/Fun": 250,
    "Seguro": 175,
    "DoorDash": 100,
    "Weed/Drink": 100,
    "Subscriptions": 75,
    "Celular": 50,
}

# After the Civic Si purchase, insurance steps up.
BUDGET_POST_CAR = dict(BUDGET_BASE, Seguro=225)
CAR_PURCHASE_MONTH = "2026-12"

MONTHLY_BUDGET = sum(BUDGET_BASE.values())          # 2450
MONTHLY_BUDGET_POST_CAR = sum(BUDGET_POST_CAR.values())  # 2500

# ---------------------------------------------------------------- income
TAKEHOME = 5000                    # base monthly take-home
EXTRA_THROUGH_DEC = 1500           # additional per month, Sept-Dec 2026
EXTRA_END_MONTH = "2026-12"

# ---------------------------------------------------------------- targets
TARGETS = {
    "debt": 5000,          # pay to zero
    "car": 10000,          # Civic Si, December 2026
    "efund": 10000,        # security fund
    "invested": 20000,     # brokerage / index
}

# Starting balances at PLAN_START
OPENING = {
    "debt": 5000,
    "car": 0,
    "efund": 0,
    "invested": 0,
}

# ---------------------------------------------------------------- ladder
# Planned allocation by month. Each month's total equals salary surplus plus
# the required DoorDash contribution:
#   Sep-Dec 2026: (6500 - 2450) + 485 = 4535/mo
#   Jan-Sep 2027: (5000 - 2500) + 485 = 2985/mo
# Order within a month = priority order for any shortfall.
LADDER = [
    ("2026-09", {"debt": 4535}),
    ("2026-10", {"debt": 465, "car": 4070}),
    ("2026-11", {"car": 4535}),
    ("2026-12", {"car": 1395, "efund": 3140}),
    ("2027-01", {"efund": 2985}),
    ("2027-02", {"efund": 2985}),
    ("2027-03", {"efund": 890, "invested": 2095}),
    ("2027-04", {"invested": 2985}),
    ("2027-05", {"invested": 2985}),
    ("2027-06", {"invested": 2985}),
    ("2027-07", {"invested": 2985}),
    ("2027-08", {"invested": 2985}),
    ("2027-09", {"invested": 2980}),
]

# Total obligations are $45,000. Salary surplus over the 13-month window covers
# $38,700. The remaining $6,300 must come from DoorDash — this is the single
# assumption the whole plan rests on.
DOORDASH_REQUIRED_MONTHLY = 485
TOTAL_OBLIGATIONS = 45000
SALARY_SURPLUS_TOTAL = 38700

# ---------------------------------------------------------------- health
MARATHON_NAME = "Kansas City Marathon"
MARATHON_DATE = date(2027, 10, 16)   # confirm exact date when registration opens
WEIGHT_TARGET_KG = 75
BODYFAT_TARGET = 12.0

# Health is scored on training compliance, not scale weight.
WEEKLY_RUN_TARGET_DEFAULT = 4        # overridden by the training block plan

# ---------------------------------------------------------------- habits
DAILY_HABITS = [
    ("read", "Read"),
    ("journal", "Journal"),
    ("learn", "Learn / grow"),
    ("app_work", "App work"),
    ("gratitude", "Say thanks"),
]

WEEKLY_HABITS = [
    ("grandma", "Call grandma"),
    ("friend", "Call a friend"),
    ("fun_day", "1 fun day"),
    ("meal_prep", "Meal prep / groceries"),
]

WEEKLY_EXERCISE_TARGET = 5           # derived from daily logs, not entered

# ---------------------------------------------------------------- 5-year
FIVE_YEAR = [
    ("$100k patrimony", "Net worth across investments, savings, and assets."),
    ("Public deployed app", "Something live, used by people who aren't me."),
    ("One big trip per year", "Every year. Non-negotiable."),
    ("$100k salary", "Supply chain / analytics track."),
    ("Move out of Kansas", "Country undecided. Out is the point."),
    ("High-value man", "Educated, organized, knowledgeable, ripped."),
]
