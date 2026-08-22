# The Board

A personal operations board for a 13-month plan: September 2026 → September 2027.

## What it does

One check-in screen a day, roughly 90 seconds. Everything else is derived from it —
no page asks you to enter the same fact twice.

| Page | Job |
|---|---|
| **Board** (home) | Net position, budget pace, streaks, training load, weekly checklist |
| **Daily check-in** | The only required input: spending, 5 habits, training, DoorDash |
| **Weekly review** | Sunday close-out, weekly checklist, optional measurements |
| **Finance** | Category burn-down, milestone ladder, balance updates |
| **Marathon** | Block plan and mileage history for KC, October 2027 |
| **Vision board** | One-year slots and the five-year list |

## The plan it encodes

**Money.** $45,000 of obligations across 13 months: clear $5,000 of debt, bank
$10,000 for a Civic Si in December 2026, build a $10,000 security fund, and get
$20,000 invested. Salary surplus covers $38,700 of that. The remaining **$6,300 has
to come from DoorDash — about $485/month, every month.** That is the plan's one
fragile assumption, and the app tracks it as an explicit line rather than hoping.

Budget is $2,450/month across nine categories, stepping to $2,500 in January when
insurance goes up post-purchase. The debt carries no interest, so if a month goes
sideways, deprioritizing debt is the cheapest lever available.

**Health.** Scored on training compliance, not the scale. Weight and body fat are
optional entries on the weekly page and no page grades you on them. The 14-month
build runs base → base II → build → peak → taper, with the cut deliberately placed
in the low-volume base phases and dropped once mileage climbs.

**Habits.** Five daily (read, journal, learn, app work, gratitude) as checkboxes;
four weekly (grandma, a friend, a fun day, meal prep) plus a five-exercise-day
target derived from the daily log.

## Color

Dark board palette. Each domain owns a signal color, so a tile's color tells you
its subject before you read the label:

| Domain | Color |
|---|---|
| Money | Emerald `#2EE6A8` |
| Health / training | Coral `#FF6B4A` |
| Habits | Violet `#9D7BFF` |
| Vision / goals | Amber `#FFC145` |

Field is `#0B1A2B` with panels at `#13293F`. Red `#FF4D6D` is reserved for
genuinely off-plan states, so it stays meaningful. All of it lives in
`lib/ui.py`; `.streamlit/config.toml` sets the matching Streamlit dark base.

## Storage

Streamlit Cloud has no durable filesystem — anything written to disk is wiped on
redeploy. The real backend is Google Sheets; local CSV is a development fallback
chosen automatically when credentials are absent.

### Rate limiting

Google allows 60 read requests per minute per user, and one dashboard render
touches four tables several times each. Reads therefore go through a cached
function (45-second TTL) over a spreadsheet handle opened once per session, and
writes clear that cache. 429s retry with exponential backoff instead of
surfacing as errors. Net effect: about four API calls per page load rather than
twenty.

Create `.streamlit/secrets.toml`:

```toml
[gcp_service_account]
type = "service_account"
project_id = "..."
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
client_email = "...@....iam.gserviceaccount.com"
client_id = "..."
token_uri = "https://oauth2.googleapis.com/token"

[sheets]
spreadsheet_key = "1AbC..."
```

Then share the spreadsheet with `client_email`. Worksheets (`spend`, `daily`,
`weekly`, `balances`) are created on first write.

## Vision board images

Drop files into `assets/vision/` named to match the slots and commit them:
`civic-si.jpg`, `marathon.jpg`, `grad-school.jpg`, `invested.jpg`,
`debt-free.jpg`, `ripped.jpg`. They replace the typographic placeholders.
Repo-committed images survive redeploys, so this needs no backend.

## Run

```bash
pip install -r requirements.txt
streamlit run Dashboard.py
```

Python is pinned to 3.11 in `runtime.txt`.

## Tuning

Everything numeric lives in `lib/config.py` — budget, income, targets, the
milestone ladder, habits. The ladder is validated to land exactly on target; if you
change an allocation, check that each month's total still equals surplus plus the
DoorDash line.
