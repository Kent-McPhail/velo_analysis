# pages/01_Mean_velocity.py
import streamlit as st, pandas as pd, matplotlib.pyplot as plt, matplotlib.dates as mdates
from src import data_loader as dl                 # you already patched sys.path
                                                 # in each file; keep that line

# ── Load once, across all pages ─────────────────
@st.cache_data(hash_funcs={pd.DataFrame: id})
def _load(): return dl.load("data/Qwik-latest.csv")
df = _load()

# ── Sidebar filters (same block you have now) ──
with st.sidebar:
    st.header("Filters")
    exercise = st.selectbox("Exercise", dl.exercises(df))
    weight   = st.number_input("Weight",
                               value=float(df["Weight"].mode()[0]), step=1.0)
    tol      = st.slider("Weight tolerance", 0.0, 2.0, 0.5, 0.1)
    min_date = df["Date"].min().to_pydatetime()
    max_date = df["Date"].max().to_pydatetime()
    start_date, end_date = st.slider(
        "Date range",
        min_value=min_date, max_value=max_date,
        value=(min_date, max_date), format="YYYY-MM-DD",
    )

# ── Filter ──────────────────────────────────────
sub = dl.filter_by(df, exercise, weight, tol)
sub = sub[(sub["Date"] >= pd.to_datetime(start_date)) &
          (sub["Date"] <= pd.to_datetime(end_date))]
if sub.empty:
    st.warning("No rows match that criteria."); st.stop()

tab_spread, tab_best = st.tabs(["Daily spread", "Best rep per set"])

# 1️⃣ DAILY SPREAD (your existing code) ------------
with tab_spread:
    daily_spread = (sub
        .groupby(sub["Date"].dt.normalize())["Concentric Average Velocity"]
        .agg(highest="max", lowest="min")
        .reset_index()
        .rename(columns={"Date": "Day"}))
    daily_spread["range"] = daily_spread["highest"] - daily_spread["lowest"]

    fig, ax = plt.subplots()
    ax.plot(daily_spread["Day"], daily_spread["highest"], marker="o",
            label="Fastest rep")
    ax.plot(daily_spread["Day"], daily_spread["lowest"], marker="o",
            label="Slowest rep")
    ax.fill_between(daily_spread["Day"],
                    daily_spread["lowest"],
                    daily_spread["highest"],
                    alpha=0.25, label="Range (fast – slow)")
    ax.set_title("Daily spread between fastest and slowest **mean**-velo reps")
    ax.set_xlabel("Date"); ax.set_ylabel("Mean velocity (m/s)")
    ax.legend(); plt.xticks(rotation=45)
    st.pyplot(fig)

# 2️⃣ BEST-REP SCATTER ------------------------------
with tab_best:
    best_mean_rep = (sub
        .sort_values("Concentric Average Velocity", ascending=False)
        .groupby(["Date", "Set"], as_index=False)
        .first()                            # keep row with highest mean velo
        .rename(columns={"Concentric Average Velocity": "best_mean"}))

    fig2, ax2 = plt.subplots()
    ax2.scatter(best_mean_rep["Date"], best_mean_rep["best_mean"],
                edgecolors="black", facecolors="none", marker="o")
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Mean velocity of best rep (m/s)")
    ax2.set_title("Fastest **mean**-velocity rep in each set")
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    plt.xticks(rotation=45); st.pyplot(fig2)

    st.dataframe(best_mean_rep.head(), use_container_width=True)