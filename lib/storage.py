"""Persistence layer.

Streamlit Cloud has no durable filesystem — anything written to disk is lost on
redeploy. So the real backend is Google Sheets. Local CSV is a development
fallback only, selected automatically when Sheets credentials are absent.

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

import os
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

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
def _client():
    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    return gspread.authorize(creds)


def _worksheet(table: str):
    gc = _client()
    sh = gc.open_by_key(st.secrets["sheets"]["spreadsheet_key"])
    try:
        ws = sh.worksheet(table)
    except Exception:
        ws = sh.add_worksheet(title=table, rows=1000, cols=len(SCHEMAS[table]) + 2)
        ws.append_row(SCHEMAS[table])
    return ws


def _csv_path(table: str) -> Path:
    return DATA_DIR / f"{table}.csv"


# ------------------------------------------------------------------ public
def backend_name() -> str:
    return "Google Sheets" if _sheets_enabled() else "Local CSV (development only)"


def read(table: str) -> pd.DataFrame:
    """Return the whole table as a DataFrame. Never raises on empty."""
    cols = SCHEMAS[table]
    if _sheets_enabled():
        try:
            records = _worksheet(table).get_all_records()
            df = pd.DataFrame(records)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not read '{table}' from Google Sheets: {exc}")
            df = pd.DataFrame()
    else:
        path = _csv_path(table)
        df = pd.read_csv(path) if path.exists() else pd.DataFrame()

    if df.empty:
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
            _worksheet(table).append_row(
                [str(v) for v in ordered], value_input_option="USER_ENTERED"
            )
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not save to Google Sheets: {exc}")
            return
    else:
        path = _csv_path(table)
        df = read(table)
        df.loc[len(df)] = ordered
        df.to_csv(path, index=False)

    read.clear() if hasattr(read, "clear") else None


def replace_where(table: str, key_col: str, key_val, row: dict) -> None:
    """Upsert: delete rows matching key, then append. Used for one-per-day rows."""
    df = read(table)
    if not df.empty:
        df = df[df[key_col].astype(str) != str(key_val)]

    cols = SCHEMAS[table]
    df.loc[len(df)] = [row.get(c, "") for c in cols]
    df = df.sort_values(key_col)

    if _sheets_enabled():
        try:
            ws = _worksheet(table)
            ws.clear()
            ws.update([cols] + df.astype(str).values.tolist())
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not save to Google Sheets: {exc}")
    else:
        df.to_csv(_csv_path(table), index=False)


def has_row(table: str, key_col: str, key_val) -> bool:
    df = read(table)
    if df.empty:
        return False
    return (df[key_col].astype(str) == str(key_val)).any()
