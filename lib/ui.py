"""Shared look and feel.

Direction: a lit operations board at night. Deep navy field, panels raised out of
it, and four signal colors that each own a domain — money is emerald, health is
coral, habits are violet, vision is amber. Color carries meaning here: if a tile
is coral you already know it's about training before you read the label.

Numerals are mono and large because the numbers are the point. Headings are
condensed signage type, the same register as a dock board.
"""

from __future__ import annotations

import streamlit as st

# ---------------------------------------------------------------- palette
FIELD = "#0B1A2B"        # page background
PANEL = "#13293F"        # raised tile
PANEL_HI = "#1B3A57"     # hover / secondary fill
TEXT = "#EAF2FA"
MUTED = "#7E9AB5"
RULE = "#23415F"

MONEY = "#2EE6A8"        # emerald
HEALTH = "#FF6B4A"       # coral
HABIT = "#9D7BFF"        # violet
VISION = "#FFC145"       # amber

GOOD = MONEY
WARN = VISION
BAD = "#FF4D6D"

ACCENTS = {
    "money": MONEY,
    "health": HEALTH,
    "habit": HABIT,
    "vision": VISION,
    "good": GOOD,
    "warn": WARN,
    "bad": BAD,
    "": MUTED,
}

# Back-compat aliases used by earlier page code.
INK = TEXT
SLATE = MUTED
SIGNAL = HEALTH


def accent_of(key: str) -> str:
    return ACCENTS.get(key or "", MUTED)


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600;700&display=swap');

.stApp {{
  background:
    radial-gradient(900px 500px at 12% -8%, #1C3E5E 0%, transparent 60%),
    radial-gradient(700px 450px at 92% 4%, #23204A 0%, transparent 55%),
    {FIELD};
}}
html, body, [class*="css"], .stMarkdown, p, li, label {{
  font-family: 'IBM Plex Sans', sans-serif;
  color: {TEXT};
}}

h1, h2, h3 {{
  font-family: 'Barlow Condensed', sans-serif !important;
  letter-spacing: .03em;
  text-transform: uppercase;
  color: {TEXT} !important;
}}
h1 {{
  font-size: 3rem !important;
  font-weight: 700 !important;
  line-height: 1.02;
  background: linear-gradient(96deg, {MONEY} 0%, {HABIT} 45%, {HEALTH} 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}}
h2 {{ font-size: 1.7rem !important; font-weight: 600 !important; }}

.eyebrow {{
  font-family: 'Barlow Condensed', sans-serif;
  text-transform: uppercase;
  letter-spacing: .18em;
  font-size: .8rem;
  color: {MUTED};
  margin: 1.8rem 0 .85rem 0;
  display: flex;
  align-items: center;
  gap: .7rem;
}}
.eyebrow::after {{
  content: "";
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, {RULE}, transparent);
}}
.eyebrow .chip {{
  width: 9px; height: 9px; border-radius: 50%;
  box-shadow: 0 0 12px currentColor;
}}

.tile {{
  position: relative;
  background: linear-gradient(160deg, {PANEL} 0%, #0F2237 100%);
  border: 1px solid {RULE};
  border-radius: 10px;
  padding: 1rem 1.05rem 1.05rem;
  height: 100%;
  overflow: hidden;
  transition: transform .16s ease, border-color .16s ease;
}}
.tile:hover {{ transform: translateY(-2px); border-color: {PANEL_HI}; }}
.tile::before {{
  content: "";
  position: absolute; inset: 0 0 auto 0; height: 3px;
  background: var(--accent, {MUTED});
}}
.tile .label {{
  font-family: 'Barlow Condensed', sans-serif;
  text-transform: uppercase;
  letter-spacing: .13em;
  font-size: .76rem;
  color: {MUTED};
  margin-bottom: .15rem;
}}
.tile .value {{
  font-family: 'IBM Plex Mono', monospace;
  font-size: 1.95rem;
  font-weight: 700;
  color: var(--accent, {TEXT});
  line-height: 1.1;
  text-shadow: 0 0 26px color-mix(in srgb, var(--accent, {TEXT}) 35%, transparent);
}}
.tile .sub {{ font-size: .78rem; color: {MUTED}; margin-top: .12rem; }}

.bar {{
  background: #0A1725;
  border-radius: 99px;
  height: 8px;
  margin-top: .6rem;
  overflow: hidden;
}}
.bar > span {{
  display: block; height: 8px; border-radius: 99px;
  background: linear-gradient(90deg,
    color-mix(in srgb, var(--accent, {MUTED}) 55%, transparent),
    var(--accent, {MUTED}));
  box-shadow: 0 0 14px color-mix(in srgb, var(--accent, {MUTED}) 55%, transparent);
}}

.pill {{
  display: inline-block;
  font-family: 'IBM Plex Mono', monospace;
  font-size: .72rem;
  padding: .16rem .55rem;
  border-radius: 99px;
  border: 1px solid var(--accent, {RULE});
  color: var(--accent, {MUTED});
}}

section[data-testid="stSidebar"] {{
  background: #091624;
  border-right: 1px solid {RULE};
}}

div[data-testid="stDataFrame"], div[data-testid="stTable"] {{
  border: 1px solid {RULE};
  border-radius: 10px;
  overflow: hidden;
}}

.stButton > button {{
  background: linear-gradient(94deg, {MONEY}, #21C9E0);
  color: #06121E;
  border: 0;
  border-radius: 8px;
  font-family: 'Barlow Condensed', sans-serif;
  text-transform: uppercase;
  letter-spacing: .12em;
  font-weight: 700;
  font-size: 1rem;
  padding: .55rem 1rem;
}}
.stButton > button:hover {{ filter: brightness(1.1); color: #06121E; }}

div[data-testid="stMetricValue"] {{ font-family: 'IBM Plex Mono', monospace; }}

@media (prefers-reduced-motion: reduce) {{
  .tile {{ transition: none; }}
  .tile:hover {{ transform: none; }}
}}
</style>
"""


def apply(page_title: str) -> None:
    st.set_page_config(page_title=page_title, page_icon="◧", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)


def eyebrow(text: str, accent: str = "") -> None:
    color = accent_of(accent)
    st.markdown(
        f'<div class="eyebrow"><span class="chip" style="background:{color};'
        f'color:{color};"></span>{text}</div>',
        unsafe_allow_html=True,
    )


def tile(label: str, value: str, sub: str = "", status: str = "",
         accent: str = "") -> None:
    color = accent_of(accent or status)
    st.markdown(
        f'<div class="tile" style="--accent:{color};">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}</div>'
        f'<div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def progress_tile(label: str, current: float, target: float, status: str = "",
                  prefix: str = "$", accent: str = "") -> None:
    color = accent_of(accent or status)
    pct = 0 if target == 0 else min(current / target, 1.0)
    st.markdown(
        f'<div class="tile" style="--accent:{color};">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{prefix}{current:,.0f}</div>'
        f'<div class="sub">of {prefix}{target:,.0f} &nbsp;·&nbsp; {pct*100:.0f}%</div>'
        f'<div class="bar"><span style="width:{pct*100:.1f}%"></span></div>'
        "</div>",
        unsafe_allow_html=True,
    )
