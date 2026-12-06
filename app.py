import pandas as pd
import plotly.express as px
import streamlit as st

from db import (
    ACCOUNT_NAME,
    ACCOUNT_NO,
    MONTHS,
    completed_rows,
    database_bytes,
    export_csv_bytes,
    format_currency,
    get_years,
    init_db,
    load_history,
    load_year,
    previous_reading,
    save_month_bill,
    save_year,
)


st.set_page_config(
    page_title="Water Supply Hub",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

st.markdown("""
<style>
    .block-container {max-width: 1280px; padding-top: 2rem; padding-bottom: 4rem;}
    [data-testid="stSidebar"] {border-right: 1px solid rgba(128,128,128,.16);}
    .hero {padding: 2rem 2.2rem; border-radius: 24px; color: white; margin-bottom: 1.4rem;
        background: linear-gradient(125deg, #082f49 0%, #0369a1 55%, #14b8a6 100%);
        box-shadow: 0 18px 50px rgba(2,132,199,.22);}
    .hero .eyebrow {font-size:.8rem; letter-spacing:.16em; text-transform:uppercase; opacity:.76;}
    .hero h1 {margin:.25rem 0 .35rem; font-size:clamp(2rem,5vw,3.4rem); line-height:1.05;}
    .hero p {margin:0; max-width:760px; opacity:.9; font-size:1.05rem;}
    div[data-testid="stMetric"] {border:1px solid rgba(128,128,128,.18); border-radius:18px;
        padding:1rem 1.1rem; background:rgba(255,255,255,.035); box-shadow:0 8px 25px rgba(15,23,42,.05);}
    div[data-testid="stMetricValue"] {white-space:normal; overflow-wrap:break-word; line-height:1.15;}
    .section-note {color:#64748b; margin-top:-.55rem; margin-bottom:1rem;}
    .status-pill {display:inline-block; padding:.35rem .7rem; border-radius:999px;
        background:#ccfbf1; color:#115e59; font-weight:700; font-size:.78rem;}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero">
  <div class="eyebrow">Water supply operations dashboard</div>
  <h1>Every drop, clearly accounted for.</h1>
  <p>Track meter readings, consumption, and bill value for account {ACCOUNT_NO} — {ACCOUNT_NAME}.</p>
</div>
""", unsafe_allow_html=True)

years = get_years()
latest_year = max(years)

with st.sidebar:
    st.markdown("## 💧 Water Supply Hub")
    st.caption(f"{ACCOUNT_NAME}\n\nAccount {ACCOUNT_NO}")
    st.markdown('<span class="status-pill">● Database connected</span>', unsafe_allow_html=True)
    st.divider()
    st.markdown("**Data safety**")
    st.caption("Download a backup after updates, especially on Streamlit Community Cloud.")
    st.download_button(
        "Download database backup", database_bytes(), "water_supply_backup.db",
        "application/x-sqlite3", width="stretch",
    )
    st.download_button(
        "Download all data as CSV", export_csv_bytes(), "water_supply_data.csv",
        "text/csv", width="stretch",
    )

overview_tab, manage_tab = st.tabs(["Overview", "Add & manage data"])

with overview_tab:
    left, right = st.columns([3, 1])
    with left:
        st.subheader("Supply overview")
        st.markdown('<p class="section-note">Meter and billing performance for the selected year.</p>', unsafe_allow_html=True)
    with right:
        selected_year = st.selectbox("Reporting year", years, index=len(years) - 1)

    df = load_year(selected_year)
    active = completed_rows(df)
    total_consumption = active["Consumption"].sum(skipna=True)
    total_amount = active["Amount"].sum(skipna=True)
    latest_reading = active["Current Reading"].dropna().iloc[-1] if active["Current Reading"].notna().any() else None
    effective_rate = total_amount / total_consumption if total_consumption else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total consumption", f"{total_consumption:,.0f}")
    m2.metric("Total amount", format_currency(total_amount))
    m3.metric("Latest reading", f"{latest_reading:,.0f}" if latest_reading is not None else "—")
    m4.metric("Months recorded", f"{len(active)} / 12")

    if active.empty:
        st.info("No water bills have been recorded for this year yet.")
    else:
        c1, c2 = st.columns([1.7, 1])
        with c1:
            fig = px.bar(
                active.dropna(subset=["Amount"]), x="Month", y="Amount", color="Amount",
                color_continuous_scale=["#bae6fd", "#0284c7", "#0f766e"],
                category_orders={"Month": MONTHS}, title=f"{selected_year} monthly bill value",
            )
            fig.update_traces(hovertemplate="%{x}<br>Rs. %{y:,.2f}<extra></extra>")
            fig.update_layout(coloraxis_showscale=False, yaxis_title="Amount (Rs.)", xaxis_title=None)
            st.plotly_chart(fig, width="stretch")
        with c2:
            st.markdown("#### Year snapshot")
            st.metric("Average consumption", f"{active['Consumption'].mean():,.2f}")
            st.metric("Average bill", format_currency(active["Amount"].mean()))
            st.metric("Effective rate", f"Rs. {effective_rate:,.2f} / unit")

    with st.expander("View monthly records"):
        st.dataframe(df, hide_index=True, width="stretch")

with manage_tab:
    st.subheader("Add or update a monthly bill")
    st.markdown('<p class="section-note">Saving an existing month updates it—no duplicate records are created.</p>', unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    with p1:
        entry_year = st.number_input("Year", min_value=2024, max_value=2100, value=latest_year, step=1)
    with p2:
        entry_month = st.selectbox("Month", MONTHS)

    existing_df = load_year(entry_year)
    existing_row = existing_df[existing_df["Month"] == entry_month]
    old_reading = float(existing_row["Current Reading"].iloc[0]) if not existing_row.empty and pd.notna(existing_row["Current Reading"].iloc[0]) else 0.0
    old_consumption = float(existing_row["Consumption"].iloc[0]) if not existing_row.empty and pd.notna(existing_row["Consumption"].iloc[0]) else 0.0
    old_amount = float(existing_row["Amount"].iloc[0]) if not existing_row.empty and pd.notna(existing_row["Amount"].iloc[0]) else 0.0
    prior = previous_reading(entry_year, entry_month)
    if prior is not None:
        st.info(f"Previous meter reading: **{prior:,.0f}**")

    with st.form(f"water_bill_{entry_year}_{entry_month}"):
        f1, f2, f3 = st.columns(3)
        with f1:
            reading = st.number_input("Current reading", min_value=0.0, value=old_reading, step=1.0, format="%.0f")
        with f2:
            consumption = st.number_input("Consumption", min_value=0.0, value=old_consumption, step=1.0, format="%.0f")
        with f3:
            amount = st.number_input("Amount (Rs.)", min_value=0.0, value=old_amount, step=0.01, format="%.2f")
        save = st.form_submit_button("Save monthly bill", type="primary", width="stretch")

    if save:
        save_month_bill(entry_year, entry_month, reading, consumption, amount)
        expected = reading - prior if prior is not None else None
        if expected is not None and abs(expected - consumption) > 0.01:
            st.warning(f"Saved, but consumption is {consumption:,.0f}; the reading difference is {expected:,.0f}. Please verify the bill.")
        else:
            st.success(f"Saved {entry_month} {entry_year}: {consumption:,.0f} units and Rs. {amount:,.2f}.")

    st.divider()
    st.subheader("Edit a full year")
    edit_years = get_years()
    edit_year = st.selectbox("Year to edit", edit_years, index=len(edit_years) - 1, key="edit_year")
    current_df = load_year(edit_year)
    edited_df = st.data_editor(
        current_df,
        column_config={
            "Month": st.column_config.TextColumn(disabled=True),
            "Current Reading": st.column_config.NumberColumn(min_value=0, step=1, format="%.0f"),
            "Consumption": st.column_config.NumberColumn(min_value=0, step=1, format="%.0f"),
            "Amount": st.column_config.NumberColumn("Amount (Rs.)", min_value=0, step=0.01, format="%.2f"),
        },
        disabled=["Month"], hide_index=True, width="stretch", key=f"editor_{edit_year}",
    )
    if st.button("Save table changes", type="primary"):
        save_year(edit_year, edited_df)
        st.success(f"Saved all changes for {edit_year}.")

    with st.expander("Recent change history"):
        history = load_history()
        if history.empty:
            st.caption("Change tracking starts with the next saved update.")
        else:
            st.dataframe(history, hide_index=True, width="stretch")
