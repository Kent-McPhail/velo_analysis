import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent))
from src import data_loader as dl

st.title("Velocity-based Training Dashboard")

# ── Load once & cache ────────────────────────────
@st.cache_data
def get_data(path): return dl.load(path)
df = get_data("data/qwik-final-09-24-2025.csv")
# ── Sidebar controls ─────────────────────────────
with st.sidebar:
    st.header("Filters")
    options = dl.exercises(df)
    if options:
        exercise = st.selectbox("Exercise", options)
    else:
        st.warning("No exercises found"); st.stop()
    weight   = st.number_input("Weight", value=float(df["Weight"].mode()[0]), step=1.0)
    tol      = st.slider("Weight tolerance", 0.0, 2.0, 0.5, 0.1)
    min_date = df["Date"].min().to_pydatetime()
    max_date = df["Date"].max().to_pydatetime()

    start_date, end_date = st.slider(
        "Date range",
        min_value=min_date,
        max_value=max_date,
        value=(min_date, max_date),  # pre-select the full span
        format="YYYY-MM-DD",
    )

# ── Filter & aggregate ───────────────────────────
sub = dl.filter_by(df, exercise, weight, tol)
sub = sub[(sub["Date"] >= pd.to_datetime(start_date)) &
          (sub["Date"] <= pd.to_datetime(end_date))]
if sub.empty:
    st.warning("No rows match that criteria."); st.stop()

daily = dl.daily_mean_velo(sub)                  # now one row per calendar day
best_per_set = dl.best_peak_per_set(sub)

daily_spread = (
    sub.groupby(sub["Date"].dt.normalize())["Concentric Average Velocity"]   # <-- change to your column name
       .agg(highest="max", lowest="min")
       .reset_index()
       .rename(columns={"Date": "Day"})
)
daily_spread["range"] = daily_spread["highest"] - daily_spread["lowest"]

daily_peak_spread = (
    sub.groupby(sub["Date"].dt.normalize())["Concentric Peak Velocity"]   # <-- change to your column name
       .agg(highest="max", lowest="min")
       .reset_index()
       .rename(columns={"Date": "Day"})
)
daily_peak_spread["range"] = daily_peak_spread["highest"] - daily_peak_spread["lowest"]


daily_mean_accel_spread = (
    sub.groupby(sub["Date"].dt.normalize())["Mean Acceleration Concentric"]   # <-- change to your column name
       .agg(highest="max", lowest="min")
       .reset_index()
       .rename(columns={"Date": "Day"})
)
daily_mean_accel_spread["range"] = daily_mean_accel_spread["highest"] - daily_mean_accel_spread["lowest"]

daily_accel_to_peak_velo_spread = (
    sub.groupby(sub["Date"].dt.normalize())["Mean Acceleration To Peak Velocity"]   # <-- change to your column name
       .agg(highest="max", lowest="min")
       .reset_index()
       .rename(columns={"Date": "Day"})
)
daily_accel_to_peak_velo_spread["range"] = daily_accel_to_peak_velo_spread["highest"] - daily_accel_to_peak_velo_spread["lowest"]

# Build daily mean of best peaks (still calendar date)
best_daily = (best_per_set
              .assign(Day=lambda d: d["Date"].dt.normalize())
              .groupby("Day")["best_peak"]
              .mean()
              .rename("best_peak")
              .reset_index()
              .rename(columns={"Day": "Date"}))

# ── already have: sub (filtered reps) ─────────────────────────────
best_per_set = dl.best_peak_per_set(sub)                     # best peak velo rep in each set
mean_per_set = dl.mean_peak_per_set(sub)                     # mean peak velo(avg) per set
best_mean_accel_per_set = dl.best_mean_accel_per_set(sub)    # best mean velo accel per set
daily_mean_velo = dl.daily_mean_velo(sub)                    # daily mean velo

# Daily mean of those set-means   → ONE row per calendar date
daily_setmean = (mean_per_set
                 .groupby("Day")["mean_peak"]
                 .mean()
                 .reset_index()
                 .rename(columns={"Day": "Date"}))            # 5.5 in your example
# ── PLOT ─────────────────────────────────────────────────────────────
fig, ax = plt.subplots()

# ▸ Hollow dots: best rep of each set (scatter, no connecting lines)
ax.scatter(
    best_per_set["Date"],
    best_per_set["best_peak"],
    facecolors="none",
    edgecolors="black",
    marker="o",
    label="Best rep of each set",
)


# ── PLOT 2: daily mean velocity range band ─────────────────────────────────────────
fig2, ax2 = plt.subplots()

# top & bottom lines
ax2.plot(daily_spread["Day"], daily_spread["highest"],
         marker="o", label="Fastest rep")
ax2.plot(daily_spread["Day"], daily_spread["lowest"],
         marker="o", label="Slowest rep")

# shaded band between them
ax2.fill_between(daily_spread["Day"],
                 daily_spread["lowest"],
                 daily_spread["highest"],
                 alpha=0.25, label="Range (fast – slow)")

ax2.set_title("Daily spread between fastest and slowest mean velo reps")
ax2.set_xlabel("Date")
ax2.set_ylabel("Mean velocity (m/s)")
ax2.legend()
ax2.xaxis.set_major_locator(mdates.DayLocator(interval=1))
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
plt.setp(ax2.get_xticklabels(), rotation=45)
plt.tight_layout()


# ── PLOT 3: daily peak velocity range band ─────────────────────────────────────────
fig3, ax3 = plt.subplots()

# top & bottom lines
ax3.plot(daily_peak_spread["Day"], daily_peak_spread["highest"],
         marker="o", label="Fastest rep")
ax3.plot(daily_peak_spread["Day"], daily_peak_spread["lowest"],
         marker="o", label="Slowest rep")

# shaded band between them
ax3.fill_between(daily_peak_spread["Day"],
                 daily_peak_spread["lowest"],
                 daily_peak_spread["highest"],
                 alpha=0.25, label="Range (fast – slow)")

ax3.set_title("Daily spread between fastest and slowest peak velo reps")
ax3.set_xlabel("Date")
ax3.set_ylabel("Peak velocity (m/s)")
ax3.legend()
ax3.xaxis.set_major_locator(mdates.DayLocator(interval=1))
ax3.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
plt.setp(ax3.get_xticklabels(), rotation=45)
plt.tight_layout()

ax.set_xlabel("Date")
ax.set_ylabel("Peak Velocity (m/s)")
ax.set_title(f"{exercise}  |  {weight} ± {tol}")



# ── PLOT 4: daily mean accel range band ─────────────────────────────────────────
fig4, ax4 = plt.subplots()

# top & bottom lines
ax4.plot(daily_mean_accel_spread["Day"], daily_mean_accel_spread["highest"],
         marker="o", label="Fastest rep")
ax4.plot(daily_mean_accel_spread["Day"], daily_mean_accel_spread["lowest"],
         marker="o", label="Slowest rep")

# shaded band between them
ax4.fill_between(daily_mean_accel_spread["Day"],
                 daily_mean_accel_spread["lowest"],
                 daily_mean_accel_spread["highest"],
                 alpha=0.25, label="Range (fast – slow)")

ax4.set_title("Daily spread between fastest and slowest Concentric Acceleration reps")
ax4.set_xlabel("Date")
ax4.set_ylabel("Peak velocity (m/s)")
ax4.legend()
ax4.xaxis.set_major_locator(mdates.DayLocator(interval=1))
ax4.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
plt.setp(ax4.get_xticklabels(), rotation=45)
plt.tight_layout()

ax.set_xlabel("Date")
ax.set_ylabel("Mean Concentric Accel (m/s^2)")
ax.set_title(f"{exercise}  |  {weight} ± {tol}")


# ── PLOT 5: daily Accel to Peak Velocity accel range band ─────────────────────────────────────────
fig5, ax5 = plt.subplots()

# top & bottom lines
ax5.plot(daily_accel_to_peak_velo_spread["Day"], daily_accel_to_peak_velo_spread["highest"],
         marker="o", label="Fastest rep")
ax5.plot(daily_accel_to_peak_velo_spread["Day"], daily_accel_to_peak_velo_spread["lowest"],
         marker="o", label="Slowest rep")

# shaded band between them
ax5.fill_between(daily_accel_to_peak_velo_spread["Day"],
                 daily_accel_to_peak_velo_spread["lowest"],
                 daily_accel_to_peak_velo_spread["highest"],
                 alpha=0.25, label="Range (fast – slow)")

ax5.set_title("Daily spread between fastest and slowest Acceleration To Peak Velocity reps")
ax5.set_xlabel("Date")
ax5.set_ylabel("Peak Acceleration(m/s)")
ax5.legend()
ax5.xaxis.set_major_locator(mdates.DayLocator(interval=1))
ax5.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
plt.setp(ax4.get_xticklabels(), rotation=45)
plt.tight_layout()

ax.set_xlabel("Date")
ax.set_ylabel("Accel to Peak Velocity (m/s^2)")
ax.set_title(f"{exercise}  |  {weight} ± {tol}")



ax.legend()
plt.xticks(rotation=45)
plt.tight_layout()
st.pyplot(fig)
st.pyplot(fig2)
st.pyplot(fig3)
st.pyplot(fig4)
st.pyplot(fig5)