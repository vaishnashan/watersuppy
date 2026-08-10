# Water Supply Streamlit Dashboard

A Streamlit dashboard based on the supplied electricity-bill reference project, adapted for water-supply data.

## Included data

- 2024: January–December
- 2025: January–December
- 2026: January–July only
- Account: `51/07/105/263/18`

The supplied workbook values are preserved as-is. Blank August–December 2026 records remain blank.

## Features

- Editable monthly table for each year
- SQLite persistence
- Current reading, consumption, and amount tracking
- Monthly consumption and amount charts
- Meter-reading trend
- Effective amount-per-consumed-unit chart
- 3-year comparison
- Average-per-month comparison so partial 2026 data is not treated like a full year
- January–July same-period comparison across all three years
- Reset button to restore the supplied data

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

`data/seed_data.csv` contains the initial data. On first run, the application creates `water_supply.db`. Any edits made in the Streamlit table are saved to that database.

To completely restore the original supplied values, click **Reset to supplied data** in the sidebar.
