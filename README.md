# Water Supply Streamlit Dashboard

A Streamlit dashboard based on the supplied electricity-bill reference project, adapted for water-supply data.

## Included data

- 2024: January–December
- 2025: January–December
- 2026: January–November
- Account: `51/07/105/263/18`

The supplied records are preserved, with the handwritten August–November 2026 updates included. December 2026 remains blank.

## Features

- Dedicated add/update form plus editable yearly table
- Change history for new updates
- Downloadable SQLite and CSV backups
- SQLite persistence
- Current reading, consumption, and amount tracking
- Monthly consumption and amount charts
- Meter-reading trend
- Effective amount-per-consumed-unit chart
- 3-year comparison
- Average-per-month comparison so partial 2026 data is not treated like a full year
- January–November same-period comparison across all three years

## Run locally

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Data files

`data/seed_data.csv` contains the initial data. On first run, the application creates `water_supply.db`. Any edits made in the Streamlit form or table are saved to that database.

SQLite changes on Streamlit Community Cloud can be lost during a restart or redeployment. Download a backup after important updates. For permanent multi-user storage, connect the app to a hosted PostgreSQL service such as Supabase.
