import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from db import MONTHS, completed_rows, get_years, init_db, load_year
from ui import footer, hero, inject_styles, sidebar_navigation, style_chart

st.set_page_config(page_title="Monthly Trends", page_icon="📊", layout="wide")
init_db()
inject_styles()
sidebar_navigation("monthly")

hero("Monthly performance", "Explore consumption, bill value, effective rates, and meter movement across the year.")
years = get_years()
year = st.selectbox("Select year", years, index=len(years) - 1)
df = completed_rows(load_year(year))

if year == 2026:
    st.caption("2026 currently contains January–November data.")

c1, c2 = st.columns(2)
with c1:
    fig_consumption = px.bar(
        df.dropna(subset=["Consumption"]),
        x="Month",
        y="Consumption",
        text="Consumption",
        category_orders={"Month": MONTHS},
        title=f"{year} — Consumption by Month",
        color_discrete_sequence=["#0284C7"],
    )
    fig_consumption.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    st.plotly_chart(style_chart(fig_consumption, "Consumption"), width="stretch", config={"displayModeBar": False})

with c2:
    fig_amount = px.bar(
        df.dropna(subset=["Amount"]),
        x="Month",
        y="Amount",
        text="Amount",
        category_orders={"Month": MONTHS},
        title=f"{year} — Bill Amount by Month",
        color_discrete_sequence=["#14B8A6"],
    )
    fig_amount.update_traces(texttemplate="Rs. %{text:,.0f}", textposition="outside")
    st.plotly_chart(style_chart(fig_amount, "Amount (Rs.)"), width="stretch", config={"displayModeBar": False})

st.divider()
st.subheader("Consumption vs bill amount")
fig_dual = go.Figure()
fig_dual.add_trace(
    go.Bar(
        x=df["Month"], y=df["Consumption"], name="Consumption",
        text=df["Consumption"], texttemplate="%{text:,.0f}", textposition="outside",
        marker_color="#0284C7", yaxis="y1",
    )
)
fig_dual.add_trace(
    go.Scatter(
        x=df["Month"], y=df["Amount"], name="Amount (Rs.)",
        mode="lines+markers+text", text=df["Amount"], texttemplate="Rs. %{text:,.0f}",
        textposition="top center", line=dict(color="#F97316", width=3), yaxis="y2",
    )
)
fig_dual.update_layout(
    xaxis=dict(title="Month", categoryorder="array", categoryarray=MONTHS),
    yaxis=dict(title="Consumption"),
    yaxis2=dict(title="Amount (Rs.)", overlaying="y", side="right"),
    legend=dict(orientation="h", y=1.1),
)
st.plotly_chart(style_chart(fig_dual, show_legend=True), width="stretch", config={"displayModeBar": False})

st.divider()
st.subheader("Current reading trend")
fig_reading = px.line(
    df.dropna(subset=["Current Reading"]),
    x="Month",
    y="Current Reading",
    markers=True,
    text="Current Reading",
    category_orders={"Month": MONTHS},
    title=f"{year} — Meter Reading",
)
fig_reading.update_traces(textposition="top center", line=dict(width=3, color="#7C3AED"))
st.plotly_chart(style_chart(fig_reading, "Meter reading"), width="stretch", config={"displayModeBar": False})

st.divider()
st.subheader("Effective amount per consumed unit")
rate_df = df.copy()
rate_df["Rs. per Unit"] = rate_df.apply(
    lambda r: (r["Amount"] / r["Consumption"])
    if pd.notna(r["Amount"]) and pd.notna(r["Consumption"]) and r["Consumption"] > 0
    else None,
    axis=1,
)
fig_rate = px.line(
    rate_df.dropna(subset=["Rs. per Unit"]),
    x="Month",
    y="Rs. per Unit",
    markers=True,
    text="Rs. per Unit",
    category_orders={"Month": MONTHS},
    title=f"{year} — Effective Rs. per Consumed Unit",
)
fig_rate.update_traces(texttemplate="%{text:.2f}", textposition="top center")
st.plotly_chart(style_chart(fig_rate, "Rs. per unit"), width="stretch", config={"displayModeBar": False})

with st.expander("View raw data"):
    st.dataframe(df, hide_index=True, width="stretch")

footer()
