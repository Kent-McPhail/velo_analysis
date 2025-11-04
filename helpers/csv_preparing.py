import pandas as pd
from pathlib import Path,PurePath
from typing import Optional

# ------------------------------------------------------------------ #
# Core loading/utilities                                             #
# ------------------------------------------------------------------ #

def load(path: str | Path = "data/qwik-analyzed-09-03-25.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])
    df["Date"] = df["Date"].dt.normalize()
    return df.sort_values("Date").reset_index(drop=True)



if __name__ == '__main__':
    print(f"CSV cleaner helper functions for my qwik_VBT analyzer")
    path = Path(r"C:\Users\Kent McPhail\PycharmProjects\velo_analysis\data\merged-09-24-2025.csv")
    ds = load(path)
    #print(ds[["Set ID", "Concentric Start Frame", "Concentric Peak Velocity Frame"]])
    ds["Frames To Peak Velocity"] = ds["Concentric Peak Velocity Frame"] - ds["Concentric Start Frame"]
    #print(ds["Frames To Peak Velocity"])
    ds["Mean Acceleration Concentric"] = (ds["Concentric Average Velocity"] / ds["Concentric Duration (milliseconds)"] * 1000).round(2)
    ds["Mean Acceleration To Peak Velocity"] = (ds["Concentric Peak Velocity"] / ds["Frames To Peak Velocity"] * 60).round(2)
    #print(ds[["Mean Acceleration To Peak Velocity", "Mean Acceleration Concentric"]])
    ds["Peak Eccentric To Concentric Start Frames"] = ds["Concentric Start Frame"] - ds["Eccentric Peak Velocity Frame"]
    ds["Peak Eccentric Velocity to Concentric Start Acceleration"] = \
        (ds["Eccentric Peak Velocity"] *-1 / ds["Peak Eccentric To Concentric Start Frames"] * 60).round(2)

    file_path = Path(r"C:\Users\Kent McPhail\PycharmProjects\velo_analysis\data\qwik-final-09-24-2025.csv")
    ds.to_csv(file_path, index=False)
