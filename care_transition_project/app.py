import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Care Transition Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Care Transition Efficiency & Placement Outcome Analytics")

# =========================
# LOAD DATA
# =========================

df = pd.read_csv("data/dataset.csv")

# Rename columns
df.columns = [
    "Date",
    "CBP_Intake",
    "CBP_Custody",
    "Transferred_to_HHS",
    "HHS_Care",
    "Discharged"
]

# Safe Date Conversion
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Remove invalid dates
df = df.dropna(subset=["Date"])

# Numeric conversion
numeric_cols = [
    "CBP_Intake",
    "CBP_Custody",
    "Transferred_to_HHS",
    "HHS_Care",
    "Discharged"
]

for col in numeric_cols:
    df[col] = (
        df[col]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("*", "", regex=False)
        .str.strip()
    )

    df[col] = pd.to_numeric(df[col], errors="coerce")

df[numeric_cols] = df[numeric_cols].fillna(0)

# Sort by date
df = df.sort_values("Date")

# =========================
# KPI CALCULATIONS
# =========================

df["Transfer_Efficiency_Ratio"] = np.where(
    df["CBP_Custody"] == 0,
    0,
    df["Transferred_to_HHS"] / df["CBP_Custody"]
)

df["Discharge_Effectiveness_Index"] = np.where(
    df["HHS_Care"] == 0,
    0,
    df["Discharged"] / df["HHS_Care"]
)

df["Pipeline_Throughput"] = (
    df["Transferred_to_HHS"] +
    df["Discharged"]
)

df["Backlog_Accumulation_Rate"] = (
    df["CBP_Intake"] -
    df["Discharged"]
)

df["Outcome_Stability_Score"] = (
    1 /
    (df["Discharged"].rolling(30).std() + 1)
).fillna(0)

# =========================
# SIDEBAR FILTER
# =========================

st.sidebar.header("📅 Date Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

start_date = st.sidebar.date_input(
    "Start Date",
    min_date
)

end_date = st.sidebar.date_input(
    "End Date",
    max_date
)

filtered_df = df[
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
]

st.success("Data Loaded Successfully ✅")
st.write(filtered_df.head())

# KPI CARDS

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Transfer Efficiency",
    f"{filtered_df['Transfer_Efficiency_Ratio'].mean():.2f}"
)

col2.metric(
    "Discharge Effectiveness",
    f"{filtered_df['Discharge_Effectiveness_Index'].mean():.2f}"
)

col3.metric(
    "Pipeline Throughput",
    f"{filtered_df['Pipeline_Throughput'].mean():,.0f}"
)

col4.metric(
    "Backlog Rate",
    f"{filtered_df['Backlog_Accumulation_Rate'].mean():,.0f}"
)

col5.metric(
    "Outcome Stability",
    f"{filtered_df['Outcome_Stability_Score'].mean():.2f}"
)

st.markdown("---")

fig1 = px.line(
    filtered_df,
    x="Date",
    y=[
        "CBP_Custody",
        "Transferred_to_HHS",
        "HHS_Care",
        "Discharged"
    ],
    title="Care Pipeline Trend Analysis"
)

st.plotly_chart(fig1, use_container_width=True)

st.markdown("---")
st.subheader("📌 Key Insights")

avg_transfer = filtered_df["Transfer_Efficiency_Ratio"].mean()
avg_discharge = filtered_df["Discharge_Effectiveness_Index"].mean()

if avg_transfer > 0.8:
    st.success("Transfer efficiency is performing well.")
else:
    st.warning("Transfer efficiency needs improvement.")

if avg_discharge > 0.03:
    st.success("Discharge outcomes are stable.")
else:
    st.warning("Discharge effectiveness is below target.")


st.subheader("📊 Intake vs Discharge")

fig2 = px.line(
    filtered_df,
    x="Date",
    y=["CBP_Intake", "Discharged"],
    markers=True
)

st.plotly_chart(fig2, use_container_width=True)

st.subheader("⚠️ Bottleneck Detection")

fig3 = px.bar(
    filtered_df.tail(100),
    x="Date",
    y="Backlog_Accumulation_Rate"
)

st.plotly_chart(fig3, use_container_width=True)

max_backlog = filtered_df["Backlog_Accumulation_Rate"].max()

st.info(f"Highest backlog observed: {max_backlog:.0f}")

st.subheader("📉 Outcome Stability")

fig4 = px.line(
    filtered_df,
    x="Date",
    y="Outcome_Stability_Score"
)

st.plotly_chart(fig4, use_container_width=True)

monthly = filtered_df.copy()

monthly["Month"] = monthly["Date"].dt.to_period("M").astype(str)

monthly_summary = (
    monthly.groupby("Month")[
        ["CBP_Intake", "Discharged"]
    ]
    .sum()
    .reset_index()
)

st.subheader("📅 Monthly Trend Analysis")

fig5 = px.bar(
    monthly_summary,
    x="Month",
    y=["CBP_Intake", "Discharged"],
    barmode="group"
)

st.plotly_chart(fig5, use_container_width=True)

st.markdown("---")

st.caption(
    "Care Transition Efficiency & Placement Outcome Analytics Dashboard | Unified Mentor Project"
)

st.subheader("🔄 Care Pipeline Flow Visualization")

total_intake = filtered_df["CBP_Intake"].sum()
total_transfer = filtered_df["Transferred_to_HHS"].sum()
total_hhs = filtered_df["HHS_Care"].sum()
total_discharge = filtered_df["Discharged"].sum()

fig_sankey = go.Figure(
    data=[
        go.Sankey(
            node=dict(
                pad=20,
                thickness=20,
                label=[
                    "CBP Intake",
                    "CBP Custody",
                    "Transferred to HHS",
                    "HHS Care",
                    "Discharged"
                ]
            ),
            link=dict(
                source=[0, 1, 2, 3],
                target=[1, 2, 3, 4],
                value=[
                    total_intake,
                    total_transfer,
                    total_transfer,
                    total_discharge
                ]
            )
        )
    ]
)

st.plotly_chart(fig_sankey, use_container_width=True)

st.markdown("---")

st.subheader("📋 Executive Summary")

st.write(f"""
• Average Transfer Efficiency: {filtered_df['Transfer_Efficiency_Ratio'].mean():.2f}

• Average Discharge Effectiveness: {filtered_df['Discharge_Effectiveness_Index'].mean():.2f}

• Average Pipeline Throughput: {filtered_df['Pipeline_Throughput'].mean():.0f}

• Maximum Backlog Observed: {filtered_df['Backlog_Accumulation_Rate'].max():.0f}

• Average Outcome Stability Score: {filtered_df['Outcome_Stability_Score'].mean():.2f}
""")