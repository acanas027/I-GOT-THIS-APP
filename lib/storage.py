"""Persistence layer.

Streamlit Cloud has no durable filesystem — anything written to disk is lost on
redeploy. So the real backend is Google Sheets. Local CSV is a development
fallback only, selected automatically when Sheets credentials are absent.

Rate limiting matters here. Google allows 60 read requests per minute per user,
and a single dashboard render touches four tables several times each. So:

  * the spreadsheet handle is opened once and cached as a resource
  * every table read goes through a cached function with a short TTL
  * writes clear that cache so the next render sees fresh data
  * 429s are retried with backoff rather than surfaced as errors

The practical effect is roughly four API calls per page load instead of twenty.

To enable Sheets, add to .streamlit/secrets.toml:

    [gcp_service_account]
    type = "service_account"
    project_id = "..."
    private_key = "..."
    client_email = "..."
    ...

    [sheets]
    spreadsheet_key = "your-sheet-key"

Then share the spreadsheet with the service account's client_email.
"""

from __future__ import annotations

import random
import time
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

CACHE_TTL = 45          # seconds
MAX_RETRIES = 4

SCHEMAS = {
    "spend": ["date", "category", "amount", "note"],
    "daily": [
        "date", "read", "journal", "learn", "app_work", "gratitude",
        "exercised", "run_miles", "doordash_earned", "note",
    ],
    "weekly": [
        "week_start", "grandma", "friend", "fun_day", "meal_prep",
        "weight_kg", "bodyfat_pct", "note",
    ],
    "balances": ["date", "account", "amount", "note"],
}


# ------------------------------------------------------------------ backend
def _sheets_enabled() -> bool:
    try:
        return "gcp_service_account" in st.secrets and "sheets" in st.secrets
    except Exception:
        return False


@st.cache_resource(show_spinner=False)
def _spreadsheet():
    """Open the spreadsheet once per session, not once per read."""
    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    gc = gspread.authorize(creds)
    return gc.open_by_key(st.secrets["sheets"]["spreadsheet_key"])


def _with_backoff(fn, *args, **kwargs):
    """Retry on rate-limit errors with exponential backoff and jitter."""
    delay = 1.0
    for attempt in range(MAX_RETRIES):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            transient = "429" in str(exc) or "Quota exceeded" in str(exc)
            if not transient or attempt == MAX_RETRIES - 1:
                raise
            time.sleep(delay + random.uniform(0, 0.4))
            delay *= 2
    return None


def _worksheet(table: str, create: bool = False):
    sh = _spreadsheet()
    try:
        return _with_backoff(sh.worksheet, table)
    except Exception:
        if not create:
            raise
        ws = _with_backoff(sh.add_worksheet, title=table, rows=2000,
                           cols=len(SCHEMAS[table]) + 2)
        _with_backoff(ws.append_row, SCHEMAS[table])
        return ws


def _csv_path(table: str) -> Path:
    return DATA_DIR / f"{table}.csv"


# ------------------------------------------------------------------ cached read
@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _fetch(table: str, _backend: str) -> pd.DataFrame:
    """Raw fetch, cached. `_backend` busts the cache if the backend changes."""
    if _backend == "sheets":
        try:
            ws = _worksheet(table, create=False)
            records = _with_backoff(ws.get_all_records)
            return pd.DataFrame(records)
        except Exception as exc:  # noqa: BLE001
            msg = str(exc)
            # A missing worksheet just means nothing has been written yet.
            if "not found" in msg.lower() or "WorksheetNotFound" in type(exc).__name__:
                return pd.DataFrame()
            raise
    path = _csv_path(table)
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def _backend_tag() -> str:
    return "sheets" if _sheets_enabled() else "csv"


def clear_cache() -> None:
    _fetch.clear()


# ------------------------------------------------------------------ public
def backend_name() -> str:
    return "Google Sheets" if _sheets_enabled() else "Local CSV (development only)"


def read(table: str) -> pd.DataFrame:
    """Return the whole table as a DataFrame. Never raises on empty or missing."""
    cols = SCHEMAS[table]
    try:
        df = _fetch(table, _backend_tag())
    except Exception as exc:  # noqa: BLE001
        st.warning(
            f"Couldn't reach Google Sheets for '{table}' just now — showing empty. "
            f"Reload in a moment. ({type(exc).__name__})"
        )
        df = pd.DataFrame()

    if df is None or df.empty:
        return pd.DataFrame(columns=cols)
    for c in cols:
        if c not in df.columns:
            df[c] = None
    return df[cols]


def append(table: str, row: dict) -> None:
    """Append one row. Missing keys are filled with empty values."""
    cols = SCHEMAS[table]
    ordered = [row.get(c, "") for c in cols]

    if _sheets_enabled():
        try:
            ws = _worksheet(table, create=True)
            _with_backoff(ws.append_row, [str(v) for v in ordered],
                          value_input_option="USER_ENTERED")
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not save to Google Sheets: {exc}")
            return
    else:
        df = read(table)
        df.loc[len(df)] = ordered
        df.to_csv(_csv_path(table), index=False)

    clear_cache()


def replace_where(table: str, key_col: str, key_val, row: dict) -> None:
    """Upsert: drop rows matching the key, then append. For one-per-day rows."""
    cols = SCHEMAS[table]
    df = read(table)
    if not df.empty:
        df = df[df[key_col].astype(str) != str(key_val)]
    df.loc[len(df)] = [row.get(c, "") for c in cols]
    df = df.sort_values(key_col)

    if _sheets_enabled():
        try:
            ws = _worksheet(table, create=True)
            _with_backoff(ws.clear)
            _with_backoff(ws.update,
                          [cols] + df.fillna("").astype(str).values.tolist())
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not save to Google Sheets: {exc}")
            return
    else:
        df.to_csv(_csv_path(table), index=False)

    clear_cache()


def has_row(table: str, key_col: str, key_val) -> bool:
    df = read(table)
    if df.empty:
        return False
    return (df[key_col].astype(str) == str(key_val)).any()
