import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Electoral Roll Dashboard", layout="wide")
st.title("Electoral Roll Analytics Dashboard")

CSV_PATH = "dashboard_summary.csv"


@st.cache_data
def load_summary(path: str) -> pd.DataFrame:
  df = pd.read_csv(path, low_memory=False)
  df.columns = [c.strip() for c in df.columns]
  return df


try:
  df = load_summary(CSV_PATH)
except Exception as e:
  st.error(f"Could not load {CSV_PATH}")
  st.exception(e)
  st.stop()

if df.empty:
  st.warning(f"{CSV_PATH} is empty.")
  st.stop()

# Auto-detect columns so minor schema differences don't crash the app
const_col = next(
    (c for c in ["Constituency_Folder", "Constituency", "constituency"] if c in df.columns),
    None,
)
part_col = next(
    (c for c in ["Part_No_Clean", "Part_No", "Booth_No"] if c in df.columns),
    None,
)
gender_col = next(
    (c for c in ["Gender_Clean", "Gender"] if c in df.columns),
    None,
)
age_col = next(
    (c for c in ["Age_Group", "Age"] if c in df.columns),
    None,
)
surname_col = next(
    (
        c
        for c in [
            "Surname_Group",
            "Resolved_Surname_Phonetic",
            "Resolved_Surname",
            "Voter_Last_Name_Clean",
        ]
        if c in df.columns
    ),
    None,
)
count_col = next(
    (c for c in ["Voter_Count", "Total_Voters", "Count"] if c in df.columns),
    None,
)

if count_col is None:
  df["_count"] = 1
  count_col = "_count"
else:
  df[count_col] = pd.to_numeric(df[count_col], errors="coerce").fillna(0)

# Sidebar filters
st.sidebar.header("Filters")
filtered = df.copy()

if const_col:
  options = ["All"] + sorted(filtered[const_col].dropna().astype(str).unique().tolist())
  sel_const = st.sidebar.selectbox("Constituency", options)
  if sel_const != "All":
    filtered = filtered[filtered[const_col].astype(str) == sel_const]

if part_col:
  parts = sorted(filtered[part_col].dropna().astype(str).unique().tolist(), key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else x))
  sel_part = st.sidebar.selectbox("Part / Booth No.", ["All"] + parts)
  if sel_part != "All":
    filtered = filtered[filtered[part_col].astype(str) == sel_part]

if gender_col:
  genders = sorted(filtered[gender_col].dropna().astype(str).unique().tolist())
  sel_gender = st.sidebar.multiselect("Gender", genders, default=genders)
  if sel_gender:
    filtered = filtered[filtered[gender_col].astype(str).isin(sel_gender)]

# KPIs
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Voters", f"{int(filtered[count_col].sum()):,}")
k2.metric("Constituencies", filtered[const_col].nunique() if const_col else 1)
k3.metric("Booths / Parts", filtered[part_col].nunique() if part_col else 0)
k4.metric("Surname Groups", filtered[surname_col].nunique() if surname_col else 0)

st.divider()

# Constituency comparison
if const_col:
  st.subheader("Constituency-Wise Voter Totals")
  c_df = (
      filtered.groupby(const_col, as_index=False)[count_col]
      .sum()
      .sort_values(count_col, ascending=False)
  )
  st.plotly_chart(px.bar(c_df, x=const_col, y=count_col, text_auto=True), use_container_width=True)

# Gender & Age
left, right = st.columns(2)
if gender_col:
  with left:
    st.subheader("Voters by Gender")
    g_df = filtered.groupby(gender_col, as_index=False)[count_col].sum()
    st.plotly_chart(px.pie(g_df, names=gender_col, values=count_col, hole=0.45), use_container_width=True)

if age_col:
  with right:
    st.subheader("Voters by Age Group")
    a_df = filtered.groupby(age_col, as_index=False)[count_col].sum()
    st.plotly_chart(px.bar(a_df, x=age_col, y=count_col, text_auto=True), use_container_width=True)

# Top surnames
if surname_col:
  st.subheader("Top Surnames")
  s_df = (
      filtered.groupby(surname_col, as_index=False)[count_col]
      .sum()
      .sort_values(count_col, ascending=False)
      .head(20)
  )
  fig_s = px.bar(s_df, x=count_col, y=surname_col, orientation="h")
  fig_s.update_layout(yaxis={"categoryorder": "total ascending"}, height=520)
  st.plotly_chart(fig_s, use_container_width=True)

with st.expander("Preview Summary Data & Columns"):
  st.write("Columns:", list(df.columns))
  st.dataframe(filtered.head(500), use_container_width=True)
