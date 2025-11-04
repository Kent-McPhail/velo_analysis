import pandas as pd
from src import data_loader as dl

def test_daily_agg():
    df = pd.DataFrame({
        "Date": ["2025-06-18", "2025-06-18", "2025-06-19"],
        "Exercise": ["hang clean"]*3,
        "Concentric Peak Velocity":    [1.2, 1.3, 1.25],
        "Concentric Average Velocity": [1.0, 1.1, 1.05],
        "Repetition Number": [1, 2, 1],
    })
    df["Date"] = pd.to_datetime(df["Date"])
    out = dl.daily_agg(df)

    # Should have two rows and correct means
    assert len(out) == 2
    assert abs(out.loc[out["Date"] == "2025-06-18", "peak"].iloc[0] - 1.25) < 1e-6


def test_best_peak_per_set():
    # Two sets, various reps → expect the single highest per set
    df = pd.DataFrame({
        "Date": ["2025-06-18"] * 4,
        "Set Order": [1, 1, 2, 2],
        "Concentric Peak Velocity": [1.20, 1.30, 0.98, 1.05],
        "Rep": [1, 2, 1, 2],          # any identifying column
    })
    out = dl.best_peak_per_set(df)

    # 1️⃣ should return exactly two rows (one per set)
    assert len(out) == 2

    # 2️⃣ Check the actual values
    row1 = out[out["Set Order"] == 1]["best_peak"].iloc[0]
    row2 = out[out["Set Order"] == 2]["best_peak"].iloc[0]
    assert abs(row1 - 1.30) < 1e-6
    assert abs(row2 - 1.05) < 1e-6

