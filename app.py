import pandas as pd
import plotly.express as px
import streamlit as st

from db import (
    ACCOUNT_NAME, ACCOUNT_NO, MONTHS, completed_rows, database_bytes, export_csv_bytes,
    format_currency, get_years, init_db, load_history, load_year, previous_reading,
    save_month_bill, save_year,
)
from ui import footer, hero, inject_styles, insight, section, sidebar_navigation, style_chart


st.set_page_config(
    page_title="Water Supply Intelligence", page_icon="💧", layout="wide",
    initial_sidebar_state="expanded",
)
init_db()
inject_styles()
sidebar_navigation("overview")

years = get_years()
latest_year = max(years)

with st.sidebar:
    st.divider()
    st.markdown('<div class="nav-label">Account</div>', unsafe_allow_html=True)
    st.caption(f"{ACCOUNT_NAME}\n\n{ACCOUNT_NO}")
    st.markdown('<div class="nav-label">Data protection</div>', unsafe_allow_html=True)
    st.caption("Keep an offline copy after important changes.")
    st.download_button(
        "Download database", database_bytes(), "water_supply_backup.db",
        "application/x-sqlite3", width="stretch",
    )
    st.download_button(
        "Export all data", export_csv_bytes(), "water_supply_data.csv", "text/csv", width="stretch",
    )

hero(
    "Water usage, clearly understood.",
    f"Professional monitoring for meter readings, consumption, and bill value · Account {ACCOUNT_NO}.",
)

overview_tab, manage_tab = st.tabs(["Overview", "Manage records"])

with overview_tab:
    filter_left, filter_right = st.columns([4, 1])
    with filter_left:
        section("Supply snapshot", "Comparable meter and billing indicators for the selected reporting year.")
    with filter_right:
        selected_year = st.selectbox("Reporting year", years, index=len(years) - 1)

    df = load_year(selected_year)
    active = completed_rows(df)
    active_months = len(active)
    total_consumption = float(active["Consumption"].sum(skipna=True))
    total_amount = float(active["Amount"].sum(skipna=True))
    latest_reading = active["Current Reading"].dropna().iloc[-1] if active["Current Reading"].notna().any() else None
    effective_rate = total_amount / total_consumption if total_consumption else 0

    prior_year = selected_year - 1 if selected_year - 1 in years else None
    prior_consumption = prior_amount = 0.0
    if prior_year and active_months:
        prior_active = completed_rows(load_year(prior_year)).iloc[:active_months]
        prior_consumption = float(prior_active["Consumption"].sum(skipna=True))
        prior_amount = float(prior_active["Amount"].sum(skipna=True))
    consumption_delta = ((total_consumption / prior_consumption) - 1) * 100 if prior_consumption else None
    amount_delta = ((total_amount / prior_amount) - 1) * 100 if prior_amount else None

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(
        "Total consumption", f"{total_consumption:,.0f} units",
        f"{consumption_delta:+.1f}% vs {prior_year}" if consumption_delta is not None else None,
        delta_color="off",
    )
    m2.metric(
        "Total bill value", format_currency(total_amount),
        f"{amount_delta:+.1f}% vs {prior_year}" if amount_delta is not None else None,
        delta_color="off",
    )
    m3.metric("Latest meter reading", f"{latest_reading:,.0f}" if latest_reading is not None else "—")
    m4.metric("Data completeness", f"{active_months} of 12", f"{active_months / 12:.0%} recorded", delta_color="off")

    st.write("")
    chart_col, insight_col = st.columns([2.15, 1], gap="large")
    with chart_col:
        with st.container(border=True):
            section("Monthly performance", "Switch between bill value and recorded water consumption.")
            metric_view = st.segmented_control(
                "Chart metric", ["Bill amount", "Consumption"], default="Bill amount",
                label_visibility="collapsed",
            )
            if active.empty:
                st.info("No records are available for this reporting year.")
            else:
                value_col = "Amount" if metric_view == "Bill amount" else "Consumption"
                fig = px.bar(
                    active.dropna(subset=[value_col]), x="Month", y=value_col, color=value_col,
                    color_continuous_scale=["#CFFAFE", "#06B6D4", "#155E75"],
                    category_orders={"Month": MONTHS},
                )
                fig.update_traces(marker_line_width=0, hovertemplate="%{x}<br>%{y:,.2f}<extra></extra>")
                fig.update_layout(coloraxis_showscale=False, height=390)
                st.plotly_chart(
                    style_chart(fig, "Amount (Rs.)" if value_col == "Amount" else "Consumption"),
                    width="stretch", config={"displayModeBar": False},
                )
    with insight_col:
        with st.container(border=True):
            section("Operational notes", "Useful context from the recorded period.")
            if active.empty:
                st.caption("Insights appear once records are added.")
            else:
                amount_rows = active.dropna(subset=["Amount"])
                consumption_rows = active.dropna(subset=["Consumption"])
                peak_amount_row = amount_rows.loc[amount_rows["Amount"].idxmax()]
                peak_consumption_row = consumption_rows.loc[consumption_rows["Consumption"].idxmax()]
                latest_row = active.iloc[-1]
                insight("Highest bill", f"{peak_amount_row['Month']} · Rs. {peak_amount_row['Amount']:,.0f}")
                insight("Peak consumption", f"{peak_consumption_row['Month']} · {peak_consumption_row['Consumption']:,.0f} units")
                insight("Latest recorded", str(latest_row["Month"]))
                insight("Average bill", format_currency(active["Amount"].mean()))
                insight("Effective rate", f"Rs. {effective_rate:,.2f} / unit")

    with st.expander("Monthly meter and billing records"):
        st.dataframe(df, hide_index=True, width="stretch")

with manage_tab:
    section("Record management", "Add one bill quickly or review an entire reporting year.")
    with st.container(border=True):
        section("Monthly entry", "Previous-reading context helps prevent incorrect consumption values.")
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
        if old_reading or old_consumption or old_amount:
            state = "Existing record—saving will update this month."
        else:
            state = "Empty period—ready for a new bill."
        if prior is not None:
            state += f" Previous reading: {prior:,.0f}."
        st.markdown(f'<div class="record-state">{state}</div>', unsafe_allow_html=True)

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
                st.warning(f"Saved, but consumption is {consumption:,.0f}; the meter difference is {expected:,.0f}. Please verify the bill.")
            else:
                st.success(f"Saved {entry_month} {entry_year}: {consumption:,.0f} units · Rs. {amount:,.2f}")

    st.write("")
    with st.expander("Advanced: edit a full year"):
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
        if st.button("Save year", type="primary"):
            save_year(edit_year, edited_df)
            st.success(f"Saved all {edit_year} changes.")

    with st.expander("Audit trail"):
        history = load_history()
        if history.empty:
            st.caption("New edits will appear here.")
        else:
            st.dataframe(history, hide_index=True, width="stretch")

footer()
