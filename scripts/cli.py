import argparse, sys
import matplotlib.pyplot as plt
from src import data_loader as dl

p = argparse.ArgumentParser()
p.add_argument("-e", "--exercise", required=True)
p.add_argument("-w", "--weight",   type=float, required=True)
p.add_argument("--file", default="data/training.csv")
args = p.parse_args()

df   = dl.load(args.file)
sub  = dl.filter_by(df, args.exercise, args.weight)
if sub.empty:
    sys.exit("No matching rows.")
daily = dl.daily_agg(sub)

plt.plot(daily["Date"], daily["peak"], marker="o")
plt.title(f"Peak velocity — {args.exercise} @ {args.weight}")
plt.show()
