import os
import sqlite3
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


def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def _to_nullable_float(value):
    if pd.isna(value) or value == "":
        return None
    return float(value)


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS water_bills (
            year INTEGER NOT NULL,
            month TEXT NOT NULL,
            month_number INTEGER NOT NULL,
            current_reading REAL,
            consumption REAL,
            amount REAL,
            PRIMARY KEY (year, month)
        )
        """
    )
    conn.commit()

    count = cur.execute("SELECT COUNT(*) FROM water_bills").fetchone()[0]
    if count == 0 and SEED_PATH.exists():
        seed = pd.read_csv(SEED_PATH)
        rows = []
        for _, row in seed.iterrows():
            rows.append(
                (
                    int(row["year"]),
                    str(row["month"]),
                    int(row["month_number"]),
                    _to_nullable_float(row["current_reading"]),
                    _to_nullable_float(row["consumption"]),
                    _to_nullable_float(row["amount"]),
                )
            )
        cur.executemany(
            """
            INSERT INTO water_bills
                (year, month, month_number, current_reading, consumption, amount)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
    conn.close()


def load_year(year):
    conn = get_conn()
    df = pd.read_sql_query(
        """
        SELECT
            month AS Month,
            current_reading AS 'Current Reading',
            consumption AS Consumption,
            amount AS Amount
        FROM water_bills
        WHERE year = ?
        ORDER BY month_number
        """,
        conn,
        params=(year,),
    )
    conn.close()
    return df


def load_all():
    conn = get_conn()
    df = pd.read_sql_query(
        """
        SELECT
            year AS Year,
            month AS Month,
            month_number AS MonthNumber,
            current_reading AS 'Current Reading',
            consumption AS Consumption,
            amount AS Amount
        FROM water_bills
        ORDER BY year, month_number
        """,
        conn,
    )
    conn.close()
    return df


def save_year(year, df):
    conn = get_conn()
    cur = conn.cursor()
    for _, row in df.iterrows():
        cur.execute(
            """
            UPDATE water_bills
            SET current_reading = ?, consumption = ?, amount = ?
            WHERE year = ? AND month = ?
            """,
            (
                _to_nullable_float(row["Current Reading"]),
                _to_nullable_float(row["Consumption"]),
                _to_nullable_float(row["Amount"]),
                int(year),
                row["Month"],
            ),
        )
    conn.commit()
    conn.close()


def reset_database():
    if DB_PATH.exists():
        os.remove(DB_PATH)
    init_db()


def completed_rows(df):
    return df[df[["Current Reading", "Consumption", "Amount"]].notna().any(axis=1)].copy()


def safe_rate(amount, consumption):
    if pd.isna(amount) or pd.isna(consumption) or consumption == 0:
        return None
    return float(amount) / float(consumption)


def format_currency(value):
    if value is None or pd.isna(value):
        return "—"
    return f"Rs. {float(value):,.2f}"
