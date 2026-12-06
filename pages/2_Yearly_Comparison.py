import pandas as pd
import plotly.express as px
import streamlit as st

from db import MONTHS, init_db, load_all
from ui import footer, hero, inject_styles, sidebar_navigation, style_chart

st.set_page_config(page_title="Yearly Comparison", page_icon="📈", layout="wide")
init_db()
inject_styles()
sidebar_navigation("yearly")

hero("Year-over-year intelligence", "Compare consumption, bill value, meter progress, and partial-year performance consistently.")
st.caption("2026 totals are year-to-date through November, so full-year totals are not directly comparable with 2024 and 2025.")

all_df = load_all()
available = all_df[all_df[["Current Reading", "Consumption", "Amount"]].notna().any(axis=1)].copy()

yearly = (
    available.groupby("Year", as_index=False)
    .agg(
        Months_Available=("Month", "count"),
        Total_Consumption=("Consumption", "sum"),
        Total_Amount=("Amount", "sum"),
        Average_Monthly_Consumption=("Consumption", "mean"),
        Average_Monthly_Amount=("Amount", "mean"),
        Latest_Reading=("Current Reading", "last"),
    )
)
yearly["Year"] = yearly["Year"].astype(str)

summary_display = yearly.rename(
    columns={
        "Months_Available": "Months Available",
        "Total_Consumption": "Total Consumption",
        "Total_Amount": "Total Amount (Rs.)",
        "Average_Monthly_Consumption": "Avg Monthly Consumption",
        "Average_Monthly_Amount": "Avg Monthly Amount (Rs.)",
        "Latest_Reading": "Latest Reading",
    }
)
st.subheader("Yearly summary")
st.dataframe(summary_display.round(2), hide_index=True, width="stretch")

c1, c2 = st.columns(2)
with c1:
    fig_total_cons = px.bar(
        yearly, x="Year", y="Total_Consumption", text="Total_Consumption",
        title="Recorded Consumption by Year",
        color_discrete_sequence=["#0284C7"],
    )
    fig_total_cons.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    st.plotly_chart(style_chart(fig_total_cons, "Consumption"), width="stretch", config={"displayModeBar": False})

with c2:
    fig_total_amount = px.bar(
        yearly, x="Year", y="Total_Amount", text="Total_Amount",
        title="Recorded Bill Amount by Year",
        color_discrete_sequence=["#14B8A6"],
    )
    fig_total_amount.update_traces(texttemplate="Rs. %{text:,.0f}", textposition="outside")
    st.plotly_chart(style_chart(fig_total_amount, "Amount (Rs.)"), width="stretch", config={"displayModeBar": False})

st.divider()
st.subheader("Fair comparison: average per available month")
c3, c4 = st.columns(2)
with c3:
    fig_avg_cons = px.bar(
        yearly, x="Year", y="Average_Monthly_Consumption", text="Average_Monthly_Consumption",
        title="Average Monthly Consumption",
        color_discrete_sequence=["#6366F1"],
    )
    fig_avg_cons.update_traces(texttemplate="%{text:,.2f}", textposition="outside")
    st.plotly_chart(style_chart(fig_avg_cons, "Avg. consumption"), width="stretch", config={"displayModeBar": False})

with c4:
    fig_avg_amount = px.bar(
        yearly, x="Year", y="Average_Monthly_Amount", text="Average_Monthly_Amount",
        title="Average Monthly Bill Amount",
        color_discrete_sequence=["#F97316"],
    )
    fig_avg_amount.update_traces(texttemplate="Rs. %{text:,.2f}", textposition="outside")
    st.plotly_chart(style_chart(fig_avg_amount, "Avg. amount (Rs.)"), width="stretch", config={"displayModeBar": False})

st.divider()
st.subheader("Month-by-month comparison")
metric = st.radio("Metric", ["Consumption", "Amount"], horizontal=True)
plot_df = available.copy()
plot_df["Year"] = plot_df["Year"].astype(str)
fig_grouped = px.bar(
    plot_df.dropna(subset=[metric]),
    x="Month",
    y=metric,
    color="Year",
    barmode="group",
    category_orders={"Month": MONTHS},
    title=f"{metric} — Month by Month Across Years",
)
fig_grouped.update_traces(texttemplate="%{y:,.0f}", textposition="outside")
st.plotly_chart(style_chart(fig_grouped, metric, show_legend=True), width="stretch", config={"displayModeBar": False})

st.divider()
st.subheader("Same-period comparison: January–November")
jan_nov = available[available["MonthNumber"] <= 11].copy()
ytd = jan_nov.groupby("Year", as_index=False)[["Consumption", "Amount"]].sum()
ytd["Year"] = ytd["Year"].astype(str)

c5, c6 = st.columns(2)
with c5:
    fig_ytd_cons = px.bar(
        ytd, x="Year", y="Consumption", text="Consumption",
        title="January–November Consumption",
        color_discrete_sequence=["#0EA5E9"],
    )
    fig_ytd_cons.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    st.plotly_chart(style_chart(fig_ytd_cons, "Consumption"), width="stretch", config={"displayModeBar": False})

with c6:
    fig_ytd_amount = px.bar(
        ytd, x="Year", y="Amount", text="Amount",
        title="January–November Bill Amount",
        color_discrete_sequence=["#10B981"],
    )
    fig_ytd_amount.update_traces(texttemplate="Rs. %{text:,.0f}", textposition="outside")
    st.plotly_chart(style_chart(fig_ytd_amount, "Amount (Rs.)"), width="stretch", config={"displayModeBar": False})

footer()
