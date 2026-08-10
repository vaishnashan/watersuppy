import pandas as pd
import plotly.express as px
import streamlit as st

from db import (
    ACCOUNT_NAME,
    ACCOUNT_NO,
    MONTHS,
    YEARS,
    completed_rows,
    format_currency,
    init_db,
    load_year,
    reset_database,
    save_year,
)

st.set_page_config(page_title="Water Supply Bills", page_icon="💧", layout="wide")
init_db()

st.markdown(
    """
    <style>
    div[data-testid="stMetricValue"] {white-space: normal; overflow-wrap: break-word;}
    .block-container {padding-top: 2rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("💧 Water Supply Bills Dashboard")
st.caption(f"Account No: {ACCOUNT_NO} — {ACCOUNT_NAME}")
st.info("Use the sidebar pages for monthly trends and 3-year comparison. Values edited here are saved locally in SQLite.")

with st.sidebar:
    st.header("Data controls")
    st.caption("The app is preloaded with the supplied 2024, 2025 and 2026 data.")
    if st.button("Reset to supplied data", use_container_width=True):
        reset_database()
        st.success("Database reset.")
        st.rerun()


tabs = st.tabs([str(year) for year in YEARS])

for tab, year in zip(tabs, YEARS):
    with tab:
        current = load_year(year)
        st.subheader(f"{year} monthly records")
        if year == 2026:
            st.caption("2026 data is available through July; August–December are intentionally blank.")

        edited = st.data_editor(
            current,
            hide_index=True,
            use_container_width=True,
            num_rows="fixed",
            key=f"editor_{year}",
            column_config={
                "Month": st.column_config.TextColumn("Month", disabled=True),
                "Current Reading": st.column_config.NumberColumn("Current Reading", min_value=0.0, step=1.0),
                "Consumption": st.column_config.NumberColumn("Consumption", min_value=0.0, step=1.0),
                "Amount": st.column_config.NumberColumn("Amount (Rs.)", min_value=0.0, step=0.01, format="%.2f"),
            },
        )

        if not edited.equals(current):
            save_year(year, edited)
            st.toast(f"{year} changes saved")

        available = completed_rows(edited)
        total_consumption = available["Consumption"].sum(skipna=True)
        total_amount = available["Amount"].sum(skipna=True)
        avg_monthly_consumption = available["Consumption"].mean(skipna=True)
        avg_monthly_amount = available["Amount"].mean(skipna=True)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Consumption", f"{total_consumption:,.0f}")
        m2.metric("Total Amount", format_currency(total_amount))
        m3.metric("Avg. Monthly Consumption", f"{avg_monthly_consumption:,.2f}" if pd.notna(avg_monthly_consumption) else "—")
        m4.metric("Avg. Monthly Amount", format_currency(avg_monthly_amount))

        chart_df = available.dropna(subset=["Amount"])
        fig = px.bar(
            chart_df,
            x="Month",
            y="Amount",
            text="Amount",
            category_orders={"Month": MONTHS},
            title=f"{year} — Monthly Water Bill Amount",
            color_discrete_sequence=["#0EA5E9"],
        )
        fig.update_traces(texttemplate="Rs. %{text:,.0f}", textposition="outside")
        fig.update_layout(yaxis_title="Amount (Rs.)", xaxis_title="Month")
        st.plotly_chart(fig, use_container_width=True)
