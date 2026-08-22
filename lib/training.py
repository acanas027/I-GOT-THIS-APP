"""Marathon block plan for Kansas City, October 2027.

14 months is a long runway, which is the whole advantage: mileage stays low and
unglamorous for most of it. The body-composition work happens in the base
phases, when volume is low enough that a deficit is survivable. Once the build
starts, the target switches to fueling performance — you do not cut to 12% while
running 35 miles a week.
"""

from __future__ import annotations

from datetime import date

from lib import config as cfg

BLOCKS = [
    {
        "name": "Base I — aerobic foundation",
        "start": date(2026, 9, 1),
        "end": date(2026, 12, 31),
        "weekly_miles": 18,
        "runs_per_week": 4,
        "long_run": 7,
        "focus": "Easy pace only. Build the habit, not the speed.",
        "body_comp": "Active cut. Volume is low enough for a modest deficit.",
    },
    {
        "name": "Base II — volume + strength",
        "start": date(2027, 1, 1),
        "end": date(2027, 3, 31),
        "weekly_miles": 24,
        "runs_per_week": 4,
        "long_run": 10,
        "focus": "Add one tempo run. Keep lifting twice a week.",
        "body_comp": "Finish the cut. Target weight and body fat by end of March.",
    },
    {
        "name": "Build — marathon specific",
        "start": date(2027, 4, 1),
        "end": date(2027, 6, 30),
        "weekly_miles": 32,
        "runs_per_week": 5,
        "long_run": 14,
        "focus": "Tempo + intervals. Long run grows every other week.",
        "body_comp": "Maintenance. Eat to train.",
    },
    {
        "name": "Peak — highest load",
        "start": date(2027, 7, 1),
        "end": date(2027, 9, 24),
        "weekly_miles": 40,
        "runs_per_week": 5,
        "long_run": 20,
        "focus": "Two 20-milers. Practice race fueling on every long run.",
        "body_comp": "Do not cut. Fuel the work.",
    },
    {
        "name": "Taper",
        "start": date(2027, 9, 25),
        "end": cfg.MARATHON_DATE,
        "weekly_miles": 22,
        "runs_per_week": 4,
        "long_run": 10,
        "focus": "Cut volume, hold intensity. Sleep is the training now.",
        "body_comp": "Hold steady. Carb load the final week.",
    },
]


def current_block(today: date | None = None) -> dict | None:
    today = today or date.today()
    for b in BLOCKS:
        if b["start"] <= today <= b["end"]:
            return b
    return None


def weeks_to_race(today: date | None = None) -> int:
    today = today or date.today()
    return max((cfg.MARATHON_DATE - today).days // 7, 0)


def weekly_targets(today: date | None = None) -> dict:
    block = current_block(today)
    if block is None:
        return {
            "weekly_miles": 0,
            "runs_per_week": 0,
            "long_run": 0,
            "block": "Off-plan",
        }
    return {
        "weekly_miles": block["weekly_miles"],
        "runs_per_week": block["runs_per_week"],
        "long_run": block["long_run"],
        "block": block["name"],
    }
