import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Failed Banks Intelligence",
    layout="wide"
)

st.title("🏦 Failed Banks Intelligence Dashboard")
st.markdown("### Financial Risk & Institutional Impact Analysis")

# -------------------------------------------------
# LOAD & CLEAN DATA
# -------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("Failed Bank data.csv", encoding="latin1")
    df.columns = df.columns.str.strip()
    df["Closing Date"] = pd.to_datetime(df["Closing Date"], errors="coerce")
    df["Year"] = df["Closing Date"].dt.year
    return df

df = load_data()

# -------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------
st.sidebar.header("🔎 Filters")

states = sorted(df["State"].dropna().unique())
selected_states = st.sidebar.multiselect(
    "Select State(s)",
    states,
    default=states
)

min_year = int(df["Year"].min())
max_year = int(df["Year"].max())

selected_years = st.sidebar.slider(
    "Year Range",
    min_year,
    max_year,
    (min_year, max_year)
)

filtered_df = df[
    (df["State"].isin(selected_states)) &
    (df["Year"] >= selected_years[0]) &
    (df["Year"] <= selected_years[1])
]

# -------------------------------------------------
# KPI SECTION (Clean & Visible)
# -------------------------------------------------
st.markdown("## 📊 Executive KPIs")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Failures", len(filtered_df))
col2.metric("States Impacted", filtered_df["State"].nunique())
col3.metric("Peak Year", int(filtered_df["Year"].value_counts().idxmax()))
col4.metric("Institutions Involved",
            filtered_df["Acquiring Institution"].nunique())

# -------------------------------------------------
# LINE CHART – Failure Trend
# -------------------------------------------------
st.markdown("## 📈 Failure Trend Over Time")

yearly_data = (
    filtered_df.groupby("Year")
    .size()
    .reset_index(name="Failures")
)

fig_line = px.line(
    yearly_data,
    x="Year",
    y="Failures",
    markers=True,
    template="plotly_dark",
    color_discrete_sequence=["#00C9A7"]
)

st.plotly_chart(fig_line, use_container_width=True)

# -------------------------------------------------
# US HEATMAP – Attractive Colors
# -------------------------------------------------
st.markdown("## 🗺 US Failure Heatmap")

state_counts = (
    filtered_df["State"]
    .value_counts()
    .reset_index()
)

state_counts.columns = ["State", "Failures"]

fig_map = px.choropleth(
    state_counts,
    locations="State",
    locationmode="USA-states",
    color="Failures",
    scope="usa",
    color_continuous_scale="Turbo",  # More vibrant
    template="plotly_dark"
)

fig_map.update_layout(
    geo=dict(bgcolor="rgba(0,0,0,0)"),
    margin=dict(l=0, r=0, t=0, b=0)
)

st.plotly_chart(fig_map, use_container_width=True)

# -------------------------------------------------
# TOP STATES BAR CHART
# -------------------------------------------------
st.markdown("## 🏆 Top 10 States by Failures")

top_states = state_counts.head(10)

fig_bar = px.bar(
    top_states,
    x="State",
    y="Failures",
    text="Failures",
    template="plotly_dark",
    color="Failures",
    color_continuous_scale="Sunset"
)

st.plotly_chart(fig_bar, use_container_width=True)

# -------------------------------------------------
# SCATTER – Institutional Impact
# -------------------------------------------------
st.markdown("## 🔍 Institutional Impact Analysis")

institution_counts = (
    filtered_df["Acquiring Institution"]
    .value_counts()
    .reset_index()
)

institution_counts.columns = ["Institution", "Acquisitions"]

fig_scatter = px.scatter(
    institution_counts.head(25),
    x="Institution",
    y="Acquisitions",
    size="Acquisitions",
    template="plotly_dark",
    color="Acquisitions",
    color_continuous_scale="Viridis"
)

fig_scatter.update_layout(xaxis_tickangle=-45)

st.plotly_chart(fig_scatter, use_container_width=True)

# -------------------------------------------------
# DATA TABLE
# -------------------------------------------------
st.markdown("## 📋 Detailed Data")
st.dataframe(filtered_df)

st.success("🚀 Enterprise Dashboard Ready")