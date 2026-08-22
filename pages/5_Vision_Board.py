import base64
from datetime import date
from pathlib import Path

import streamlit as st

from lib import config as cfg
from lib import finance, training, ui

ui.apply("Vision board")

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "vision"
ASSETS.mkdir(parents=True, exist_ok=True)
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

# Slots the board expects. Drop a file named <slug>.jpg into assets/vision/
# and it replaces the typographic placeholder.
SLOTS = [
    ("civic-si", "Civic Si", "December 2026 · $10,000 · cash"),
    ("marathon", cfg.MARATHON_NAME, f"{cfg.MARATHON_DATE:%B %Y} · age 25"),
    ("grad-school", "Start graduate school", "Applications, then a seat in the fall."),
    ("invested", "$20,000 invested", "September 2027"),
    ("debt-free", "Zero debt", "December 2026"),
    ("ripped", "75 kg · under 12%", "March 2027"),
]

ACCENT_FOR = {
    "civic-si": ui.VISION,
    "marathon": ui.HEALTH,
    "grad-school": ui.HABIT,
    "invested": ui.MONEY,
    "debt-free": ui.MONEY,
    "ripped": ui.HEALTH,
}

today = date.today()

st.title("Vision board")
st.caption(
    f"{(cfg.MARATHON_DATE - today).days} days to the start line · "
    f"{(cfg.PLAN_END - today).days} days to $30,000"
)


def _img_for(slug: str) -> Path | None:
    for ext in EXTS:
        p = ASSETS / f"{slug}{ext}"
        if p.exists():
            return p
    return None


def _b64(p: Path) -> str:
    return base64.b64encode(p.read_bytes()).decode()


def _card(slug: str, title: str, sub: str) -> str:
    img = _img_for(slug)
    if img:
        mime = "image/png" if img.suffix == ".png" else "image/jpeg"
        body = (
            f'<div style="height:190px;background-image:url(data:{mime};base64,{_b64(img)});'
            'background-size:cover;background-position:center;"></div>'
        )
    else:
        tone = ACCENT_FOR.get(slug, ui.VISION)
        body = (
            f'<div style="height:190px;display:flex;align-items:center;'
            'justify-content:center;background:linear-gradient(150deg,'
            f'color-mix(in srgb,{tone} 26%,{ui.PANEL}) 0%,#0C1F33 100%);'
            f'color:{tone};'
            'font-family:\'Barlow Condensed\',sans-serif;text-transform:uppercase;'
            'letter-spacing:.08em;font-size:1.6rem;font-weight:700;text-align:center;'
            f'padding:1rem;text-shadow:0 0 30px color-mix(in srgb,{tone} 45%,transparent);'
            f'">{title}</div>'
        )
    tone = ACCENT_FOR.get(slug, ui.VISION)
    return (
        f'<div style="border:1px solid {ui.RULE};border-radius:10px;overflow:hidden;'
        f'margin-bottom:1rem;background:{ui.PANEL};border-top:3px solid {tone};">{body}'
        f'<div style="padding:.65rem .85rem;">'
        f'<div style="font-family:\'Barlow Condensed\',sans-serif;text-transform:uppercase;'
        f'letter-spacing:.09em;color:{tone};font-weight:600;font-size:1.05rem;">{title}</div>'
        f'<div style="font-size:.78rem;color:{ui.MUTED};">{sub}</div>'
        "</div></div>"
    )


ui.eyebrow("One year out", "vision")
cols = st.columns(3)
for i, (slug, title, sub) in enumerate(SLOTS):
    cols[i % 3].markdown(_card(slug, title, sub), unsafe_allow_html=True)

with st.expander("Add your own images"):
    st.markdown(
        "Drop image files into `assets/vision/` and commit them, named to match the "
        "slot: `civic-si.jpg`, `marathon.jpg`, `out-of-kansas.jpg`, `invested.jpg`, "
        "`debt-free.jpg`, `ripped.jpg`. They replace the placeholder cards "
        "automatically. Images live in the repo, so redeploys don't wipe them."
    )
    up = st.file_uploader("Preview an image here (session only — commit it to keep it)",
                          type=["jpg", "jpeg", "png", "webp"])
    if up:
        st.image(up, width="stretch")

# ------------------------------------------------------------------ 5 year
ui.eyebrow("Five years out", "vision")
fcols = st.columns(3)
for i, (title, detail) in enumerate(cfg.FIVE_YEAR):
    with fcols[i % 3]:
        st.markdown(
            f'<div class="tile" style="--accent:{ui.VISION};">'
            f'<div class="label">{i+1:02d}</div>'
            f'<div style="font-family:\'Barlow Condensed\',sans-serif;'
            f'text-transform:uppercase;letter-spacing:.06em;font-size:1.2rem;'
            f'font-weight:600;color:{ui.VISION};line-height:1.2;">{title}</div>'
            f'<div class="sub" style="margin-top:.35rem;">{detail}</div></div>',
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------ now
ui.eyebrow("Where you actually are", "vision")
bal = finance.balances(today)
n1, n2, n3 = st.columns(3)
with n1:
    ui.tile("Net position", f"${bal['efund'] + bal['invested'] + bal['car'] - bal['debt']:,.0f}",
            "savings + invested + car fund − debt", accent="money")
with n2:
    block = training.current_block(today)
    ui.tile("Training", block["name"] if block else "Not started",
            f"{training.weeks_to_race(today)} weeks to race", accent="health")
with n3:
    ui.tile("Days into the plan", f"{max((today - cfg.PLAN_START).days, 0)}",
            f"of {(cfg.PLAN_END - cfg.PLAN_START).days}", accent="vision")
