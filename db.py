import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "water_supply.db"
SEED_PATH = BASE_DIR / "data" / "seed_data.csv"
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
YEARS = [2024, 2025, 2026]
ACCOUNT_NO = "51/07/105/263/18"
ACCOUNT_NAME = "District Secretariat"


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _to_nullable_float(value):
    if value is None or pd.isna(value) or value == "":
        return None
    return float(value)


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS water_bills (
                year INTEGER NOT NULL,
                month TEXT NOT NULL,
                month_number INTEGER NOT NULL,
                current_reading REAL,
                consumption REAL,
                amount REAL,
                PRIMARY KEY (year, month)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bill_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                changed_at TEXT NOT NULL,
                year INTEGER NOT NULL,
                month TEXT NOT NULL,
                old_reading REAL,
                old_consumption REAL,
                old_amount REAL,
                new_reading REAL,
                new_consumption REAL,
                new_amount REAL,
                source TEXT NOT NULL DEFAULT 'ui'
            )
        """)
        seed = pd.read_csv(SEED_PATH) if SEED_PATH.exists() else None
        count = conn.execute("SELECT COUNT(*) FROM water_bills").fetchone()[0]
        if count == 0 and seed is not None:
            conn.executemany(
                """INSERT INTO water_bills
                   (year, month, month_number, current_reading, consumption, amount)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                [
                    (
                        int(row["year"]), str(row["month"]), int(row["month_number"]),
                        _to_nullable_float(row["current_reading"]),
                        _to_nullable_float(row["consumption"]),
                        _to_nullable_float(row["amount"]),
                    )
                    for _, row in seed.iterrows()
                ],
            )
        for year in YEARS:
            _ensure_year(conn, year)

        # Streamlit Cloud can retain an older SQLite file between deployments.
        # Reconcile supplied values into blank cells only, preserving every
        # non-null value that a user has already entered through the live UI.
        if seed is not None:
            conn.executemany(
                """UPDATE water_bills
                   SET current_reading = COALESCE(current_reading, ?),
                       consumption = COALESCE(consumption, ?),
                       amount = COALESCE(amount, ?)
                   WHERE year = ? AND month = ?""",
                [
                    (
                        _to_nullable_float(row["current_reading"]),
                        _to_nullable_float(row["consumption"]),
                        _to_nullable_float(row["amount"]),
                        int(row["year"]),
                        str(row["month"]),
                    )
                    for _, row in seed.iterrows()
                ],
            )


def _ensure_year(conn, year):
    for month_number, month in enumerate(MONTHS, start=1):
        conn.execute(
            """INSERT OR IGNORE INTO water_bills
               (year, month, month_number, current_reading, consumption, amount)
               VALUES (?, ?, ?, NULL, NULL, NULL)""",
            (int(year), month, month_number),
        )


def ensure_year(year):
    with get_conn() as conn:
        _ensure_year(conn, year)


def get_years():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT year FROM water_bills ORDER BY year").fetchall()
    return [row[0] for row in rows]


def load_year(year):
    with get_conn() as conn:
        return pd.read_sql_query(
            """SELECT month AS Month, current_reading AS 'Current Reading',
                      consumption AS Consumption, amount AS Amount
               FROM water_bills WHERE year = ? ORDER BY month_number""",
            conn,
            params=(int(year),),
        )


def load_all():
    with get_conn() as conn:
        return pd.read_sql_query(
            """SELECT year AS Year, month AS Month, month_number AS MonthNumber,
                      current_reading AS 'Current Reading', consumption AS Consumption,
                      amount AS Amount
               FROM water_bills ORDER BY year, month_number""",
            conn,
        )


def save_month_bill(year, month, current_reading, consumption, amount, source="ui"):
    if month not in MONTHS:
        raise ValueError("Invalid month")
    values = tuple(_to_nullable_float(v) for v in (current_reading, consumption, amount))
    if any(value is not None and value < 0 for value in values):
        raise ValueError("Reading, consumption, and amount cannot be negative")

    with get_conn() as conn:
        _ensure_year(conn, year)
        old = conn.execute(
            """SELECT current_reading, consumption, amount FROM water_bills
               WHERE year = ? AND month = ?""",
            (int(year), month),
        ).fetchone() or (None, None, None)
        conn.execute(
            """UPDATE water_bills SET current_reading = ?, consumption = ?, amount = ?
               WHERE year = ? AND month = ?""",
            (*values, int(year), month),
        )
        if old != values:
            conn.execute(
                """INSERT INTO bill_history
                   (changed_at, year, month, old_reading, old_consumption, old_amount,
                    new_reading, new_consumption, new_amount, source)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    datetime.now(timezone.utc).isoformat(), int(year), month,
                    *old, *values, source,
                ),
            )


def save_year(year, df, source="table editor"):
    for _, row in df.iterrows():
        save_month_bill(
            year, row["Month"], row["Current Reading"], row["Consumption"],
            row["Amount"], source,
        )


def previous_reading(year, month):
    month_number = MONTHS.index(month) + 1
    with get_conn() as conn:
        if month_number > 1:
            row = conn.execute(
                """SELECT current_reading FROM water_bills
                   WHERE year = ? AND month_number = ?""",
                (int(year), month_number - 1),
            ).fetchone()
        else:
            row = conn.execute(
                """SELECT current_reading FROM water_bills
                   WHERE year = ? AND month_number = 12""",
                (int(year) - 1,),
            ).fetchone()
    return row[0] if row and row[0] is not None else None


def load_history(limit=25):
    with get_conn() as conn:
        return pd.read_sql_query(
            """SELECT changed_at AS 'Changed (UTC)', year AS Year, month AS Month,
                      old_reading AS 'Old Reading', new_reading AS 'New Reading',
                      old_consumption AS 'Old Consumption', new_consumption AS 'New Consumption',
                      old_amount AS 'Old Amount', new_amount AS 'New Amount', source AS Source
               FROM bill_history ORDER BY id DESC LIMIT ?""",
            conn,
            params=(int(limit),),
        )


def completed_rows(df):
    return df[df[["Current Reading", "Consumption", "Amount"]].notna().any(axis=1)].copy()


def database_bytes():
    return DB_PATH.read_bytes()


def export_csv_bytes():
    exported = load_all().rename(
        columns={
            "Year": "year", "Month": "month", "MonthNumber": "month_number",
            "Current Reading": "current_reading", "Consumption": "consumption",
            "Amount": "amount",
        }
    )
    return exported.to_csv(index=False).encode("utf-8")


def safe_rate(amount, consumption):
    if pd.isna(amount) or pd.isna(consumption) or consumption == 0:
        return None
    return float(amount) / float(consumption)


def format_currency(value):
    if value is None or pd.isna(value):
        return "—"
    return f"Rs. {float(value):,.2f}"
