import pandas as pd
from pathlib import Path
from typing import Optional

# ------------------------------------------------------------------ #
# Core loading/utilities                                             #
# ------------------------------------------------------------------ #

def load(path: str | Path = "data/qwik-analyzed-09-03-25.csv") -> pd.DataFrame:
    """
    Read the CSV and return a tidy, date‑sorted DataFrame.

    The 'Date' column is parsed to datetime and sorted ascending.
    """
    df = pd.read_csv(path, parse_dates=["Date"])
    df["Date"] = df["Date"].dt.normalize()
    return df.sort_values("Date").reset_index(drop=True)


def exercises(df: pd.DataFrame) -> list[str]:
    """Return a unique list of exercise names."""
    return sorted(df["Exercise"].dropna().unique().tolist())


def filter_by(df: pd.DataFrame, ex: str, weight: float, tol: float = 0.5) -> pd.DataFrame:
    """
    Filter for a specific exercise and weight ± tol.

    Parameters
    ----------
    df : DataFrame
    ex : str
        Exercise name to keep.
    weight : float
        Target load (same units as the 'Weight' column).
    tol : float, default 0.5
        Allowed absolute deviation from `weight`.
    """
    return df[(df["Exercise"] == ex) & (df["Weight"].sub(weight).abs() <= tol)]


# ------------------------------------------------------------------ #
# Date helpers                                                       #
# ------------------------------------------------------------------ #

def to_calendar_date(series: pd.Series) -> pd.Series:
    """
    Collapse timestamps to pure calendar dates (YYYY‑MM‑DD).

    Removes any timezone information and clock time so that all
    timestamps on the same day share the exact same key.
    """
    ts = pd.to_datetime(series, utc=True).dt.tz_localize(None)
    return ts.dt.date


# ------------------------------------------------------------------ #
# Aggregations                                                       #
# ------------------------------------------------------------------ #

def daily_mean_velo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Mean peak & average velocity per calendar day (all reps).

    Returns
    -------
    DataFrame with columns:
        Date  |  peak  |  avg  | reps
    """
    df = df.copy()
    df["Day"] = to_calendar_date(df["Date"])
    grp = (
        df.groupby("Day")
          .agg(avg =("Concentric Average Velocity", "mean"),
               reps=("Repetition Number",           "count"))
          .reset_index()
          .rename(columns={"Day": "Date"})
    )
    return grp


def best_peak_per_set(
    df: pd.DataFrame,
    peak_col: str = "Concentric Peak Velocity",
    set_col : Optional[str] = None,
) -> pd.DataFrame:
    """
    One row per set containing that set's best (max) concentric peak velocity.

    Returns columns: Date | <set_col> | best_peak
    """
    if set_col is None:
        for cand in ["Set Order", "Set", "Set ID", "Set Number"]:
            if cand in df.columns:
                set_col = cand
                break
        else:
            raise KeyError("Set identifier column not found; pass set_col=…")

    if peak_col not in df.columns:
        raise KeyError(f"{peak_col!r} not found in dataframe.")

    idx = df.groupby(["Date", set_col])[peak_col].idxmax()
    out = (
        df.loc[idx, ["Date", set_col, peak_col]]
          .rename(columns={peak_col: "best_peak"})
          .reset_index(drop=True)
    )
    return out


def mean_peak_per_set(
    df: pd.DataFrame,
    peak_col: str = "Concentric Peak Velocity",
    set_col : Optional[str] = None,
) -> pd.DataFrame:
    """
    One row per set with that set's MEAN peak velocity (average of every rep).

    Returns columns: Day | <set_col> | mean_peak
    """
    if set_col is None:
        for cand in ["Set Order", "Set", "Set ID", "Set Number"]:
            if cand in df.columns:
                set_col = cand
                break
        else:
            raise KeyError("Set identifier column not found; pass set_col=…")

    df = df.copy()
    df["Day"] = to_calendar_date(df["Date"])

    mean_set = (
        df.groupby(["Day", set_col])[peak_col]
          .mean()
          .rename("mean_peak")
          .reset_index()
    )
    return mean_set

def best_mean_accel_per_set(
    df: pd.DataFrame,
    peak_col: str = "Mean Acceleration Concentric",
    set_col : Optional[str] = None,
) -> pd.DataFrame:
    """
    One row per set containing that set's best (max) concentric peak velocity.

    Returns columns: Date | <set_col> | best_peak
    """
    if set_col is None:
        for cand in ["Set Order", "Set", "Set ID", "Set Number"]:
            if cand in df.columns:
                set_col = cand
                break
        else:
            raise KeyError("Set identifier column not found; pass set_col=…")

    if peak_col not in df.columns:
        raise KeyError(f"{peak_col!r} not found in dataframe.")

    idx = df.groupby(["Date", set_col])[peak_col].idxmax()
    out = (
        df.loc[idx, ["Date", set_col, peak_col]]
          .rename(columns={peak_col: "best_mean_accel_peak"})
          .reset_index(drop=True)
    )
    return out
