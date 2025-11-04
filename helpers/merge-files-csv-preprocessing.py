#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
import pandas as pd

# Columns to pull from the source CSV
DEFAULT_PULL_COLS = ["Date", "Exercise", "Tags", "Weight", "Weight Unit", "Notes"]

# Common synonyms for Set ID and the pulled columns (case/space/punct tolerant)
SYNONYMS = {
    "set id": ["set id", "set_id", "setid", "id", "set-id"],
    "date": ["date", "session date", "workout date"],
    "exercise": ["exercise", "movement", "lift"],
    "tags": ["tags", "label", "labels"],
    "weight": ["weight", "load", "mass"],
    "weight unit": ["weight unit", "unit", "units", "load unit", "mass unit"],
    "notes": ["notes", "comment", "comments", "note", "remarks"],
}

def normalize(s: str) -> str:
    """Lower-case, strip, collapse spaces and basic punctuation to compare headers."""
    import re
    s = s.lower().strip()
    s = re.sub(r"[_\\-\\s]+", " ", s)
    s = re.sub(r"[^\\w\\s]", "", s)
    return s

def find_column(df: pd.DataFrame, wanted: str) -> str | None:
    """Find a column in df matching 'wanted' using synonyms and normalization."""
    norm_to_actual = {normalize(c): c for c in df.columns}
    candidates = [normalize(wanted)]
    for syn in SYNONYMS.get(wanted.lower(), []):
        candidates.append(normalize(syn))
    for cand in candidates:
        if cand in norm_to_actual:
            return norm_to_actual[cand]
    return None

def find_in_columns(columns: list[str], wanted: str) -> str | None:
    """Like find_column, but for a list of column names."""
    norm_to_actual = {normalize(c): c for c in columns}
    candidates = [normalize(wanted)]
    for syn in SYNONYMS.get(wanted.lower(), []):
        candidates.append(normalize(syn))
    for cand in candidates:
        if cand in norm_to_actual:
            return norm_to_actual[cand]
    return None

def read_csv_all_str(path: Path) -> pd.DataFrame:
    # Read as strings to preserve IDs and not lose things like leading zeros or 'NA'
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)

def choose_id_column(df: pd.DataFrame, explicit_id: str | None) -> str:
    if explicit_id:
        if explicit_id in df.columns:
            return explicit_id
        # try tolerant lookup
        col = find_column(df, explicit_id)
        if col:
            return col
        raise SystemExit(f"ERROR: ID column '{explicit_id}' not found in columns: {list(df.columns)}")
    # auto-detect
    col = find_column(df, "Set ID")
    if not col:
        raise SystemExit(
            "ERROR: Could not detect 'Set ID' column. "
            f"Available columns: {list(df.columns)}"
        )
    return col

def main():
    p = argparse.ArgumentParser(description="Merge selected columns from source.csv into target.csv by Set ID.")
    p.add_argument("--source", required=True, type=Path, help="CSV to pull from (has the authoritative columns).")
    p.add_argument("--target", required=True, type=Path, help="CSV to enrich (left-joined by Set ID).")
    p.add_argument("-o", "--out", required=True, type=Path, help="Output CSV path.")
    p.add_argument("--id", default=None, help="Name of the Set ID column (optional; autodetects).")
    p.add_argument("--cols", default=",".join(DEFAULT_PULL_COLS),
                   help="Comma-separated list of columns to pull from source "
                        f"(default: {', '.join(DEFAULT_PULL_COLS)}).")
    p.add_argument("--overwrite", action="store_true",
                   help="Overwrite target values with source values (otherwise only fill blanks).")
    args = p.parse_args()

    # Read
    src = read_csv_all_str(args.source)
    tgt = read_csv_all_str(args.target)

    # Keys
    src_id = choose_id_column(src, args.id)
    tgt_id = choose_id_column(tgt, args.id)


if __name__ == "__main__":
    main()
