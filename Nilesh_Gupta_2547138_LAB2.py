import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Shopping Behaviour Analysis", layout="wide")

# ---------- DARK THEME + CARD STYLE (CLEAN, NO EXTRA BARS) ----------
st.markdown(
    """
    <style>
    /* MAIN BACKGROUND (ALMOST BLACK) */
    .stApp {
        background-color: #020617;   /* Very dark navy / almost black */
        font-family: 'Poppins', 'Segoe UI', 'Arial', sans-serif;
    }

    /* SIDEBAR */
    [data-testid="stSidebar"] {
        background-color: #020617;   /* Same as main for clean look */
    }

    [data-testid="stSidebar"] * {
        color: white;
        font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
    }

    /* HEADINGS & LABELS */
    h1, h2, h3, label {
        color: white;
        font-family: 'Poppins', 'Segoe UI', Arial, sans-serif;
        letter-spacing: 0.5px;
    }

    /* CARD STYLE */
    .card {
        background-color: #020617;   /* Dark card */
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0px 4px 15px rgba(0,0,0,0.6);
        margin-bottom: 25px;
    }

    /* REMOVE TOP & BOTTOM BARS */
    header {visibility: hidden;}
    footer {visibility: hidden;}

    </style>
    """,
    unsafe_allow_html=True
)


# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    df = pd.read_csv("shopping_behavior_updated.csv")
    return df

df = load_data()

# ---------- SIDEBAR FILTERS ----------
st.sidebar.title("Filters")

# 2 Multiselect
category = st.sidebar.multiselect("Category", df["Category"].unique())
gender = st.sidebar.multiselect("Gender", df["Gender"].unique())

# 1 Slider
age_range = st.sidebar.slider(
    "Age Range",
    int(df["Age"].min()),
    int(df["Age"].max()),
    (18, 60)
)

# 1 Selectbox
payment = st.sidebar.selectbox(
    "Payment Method",
    ["All"] + list(df["Payment Method"].unique())
)

# ---------- FILTER DATA ----------
filtered_df = df.copy()

if category:
    filtered_df = filtered_df[filtered_df["Category"].isin(category)]

if gender:
    filtered_df = filtered_df[filtered_df["Gender"].isin(gender)]

filtered_df = filtered_df[
    (filtered_df["Age"] >= age_range[0]) &
    (filtered_df["Age"] <= age_range[1])
]

if payment != "All":
    filtered_df = filtered_df[filtered_df["Payment Method"] == payment]

# ---------- MAIN TITLE ONLY (NO EXTRA BLOCKS) ----------
st.markdown("<h1 style='margin-bottom:30px;'>Shopping Behaviour Visual Analytics</h1>", unsafe_allow_html=True)

# ---------- KPI SECTION (BELOW HEADING) ----------
kpi1, kpi2, kpi3 = st.columns(3)

# Total Purchase Amount
with kpi1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Total Purchase Amount")
    st.markdown(
        f"<h2 style='color:#3b82f6;'>$ {filtered_df['Purchase Amount (USD)'].sum():,.2f}</h2>",
        unsafe_allow_html=True
    )
    st.markdown("</div>", unsafe_allow_html=True)

# Average Purchase Value
with kpi2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Average Purchase Value")
    st.markdown(
        f"<h2 style='color:#22c55e;'>$ {filtered_df['Purchase Amount (USD)'].mean():,.2f}</h2>",
        unsafe_allow_html=True
    )
    st.markdown("</div>", unsafe_allow_html=True)

# Purchase Count by Gender & Age Group
with kpi3:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Purchase Count (Gender × Age)")

    age_bins = [0, 20, 30, 40, 50, 60, 100]
    age_labels = ["<20", "20-30", "30-40", "40-50", "50-60", "60+"]

    temp_df = filtered_df.copy()
    temp_df["Age Group"] = pd.cut(temp_df["Age"], bins=age_bins, labels=age_labels)

    count_val = temp_df.groupby(["Gender", "Age Group"]).size().sum()

    st.markdown(
        f"<h2 style='color:#facc15;'>{count_val}</h2>",
        unsafe_allow_html=True
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ---------- LAYOUT (ONLY CARDS WITH CHARTS) ----------
col1, col2 = st.columns([1, 1.2])

# ---------- CARD 1 : BAR CHART ----------
with col1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Purchase Distribution by Category")

    cat_data = filtered_df["Category"].value_counts()

    fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    ax.bar(cat_data.index, cat_data.values, color="#3b82f6")
    ax.set_xlabel("Category", color="black")
    ax.set_ylabel("Count", color="black")
    ax.set_title("Category Distribution", color="black")
    plt.xticks(rotation=45)

    ax.tick_params(axis='x', colors='black')
    ax.tick_params(axis='y', colors='black')
    ax.grid(True, alpha=0.3)

    st.pyplot(fig)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- CARD 2 : LINE CHART ----------
with col2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Average Purchase Trend by Age")

    age_trend = filtered_df.groupby("Age")["Purchase Amount (USD)"].mean()

    fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    ax.plot(age_trend.index, age_trend.values, marker="o", color="#22c55e")
    ax.set_xlabel("Age", color="black")
    ax.set_ylabel("Average Amount", color="black")
    ax.set_title("Purchase Trend", color="black")

    ax.tick_params(axis='x', colors='black')
    ax.tick_params(axis='y', colors='black')
    ax.grid(True, alpha=0.3)

    st.pyplot(fig)
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- FULL WIDTH CARD : SCATTER PLOT ----------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("Spending Pattern by Age")

fig, ax = plt.subplots(figsize=(10, 4), dpi=100)
fig.patch.set_facecolor("white")
ax.set_facecolor("white")

ax.scatter(
    filtered_df["Age"],
    filtered_df["Purchase Amount (USD)"],
    alpha=0.6,
    color="#facc15"
)

ax.set_xlabel("Age", color="black")
ax.set_ylabel("Purchase Amount", color="black")
ax.set_title("Age vs Purchase Amount", color="black")

ax.tick_params(axis='x', colors='black')
ax.tick_params(axis='y', colors='black')
ax.grid(True, alpha=0.3)

st.pyplot(fig)
st.markdown("</div>", unsafe_allow_html=True)
