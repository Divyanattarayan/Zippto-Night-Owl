"""Zippto Night Owl - data cleaning (M1). STAGE 1 of 2.

Does only what is safe before the orders.csv audit: load, fingerprint,
remove exact duplicate rows, and log before/after counts.
Time zones, test orders, cities, refunds and ID rules are NOT applied yet.

Run:  python clean_data.py --input data/raw/orders.csv --outdir data/processed
"""
import argparse
import hashlib
from pathlib import Path

import pandas as pd


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def log_step(steps, issue, method, before, after):
    steps.append({"issue": issue, "rows_affected": before - after, "method": method,
                  "rows_before": before, "rows_after": after})


def remove_exact_duplicates(df, steps):
    """Drop rows identical in every column, keeping the first copy."""
    out = df.drop_duplicates(keep="first")
    log_step(steps, "Exact duplicate rows", "Keep first copy", len(df), len(out))
    return out, df[df.duplicated(keep="first")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--outdir", type=Path, default=Path("data/processed"))
    args = ap.parse_args()

    # Never write beside the original, so it cannot be overwritten
    if args.outdir.resolve() == args.input.resolve().parent:
        raise SystemExit("--outdir must differ from the raw data folder")
    args.outdir.mkdir(parents=True, exist_ok=True)

    original = sha256(args.input)
    raw = pd.read_csv(args.input, dtype=str, keep_default_na=False)
    steps = []
    stage1, removed = remove_exact_duplicates(raw, steps)

    stage1.to_csv(args.outdir / "orders_stage1.csv", index=False)
    removed.to_csv(args.outdir / "removed_exact_duplicates.csv", index=False)
    pd.DataFrame(steps).to_csv(args.outdir / "cleaning_log.csv", index=False)
    assert sha256(args.input) == original, "Original file changed"

    print(pd.DataFrame(steps).to_string(index=False))
    print("\nSTAGE 1 ONLY: this file is not fully cleaned. Do not use it for answers.")


if __name__ == "__main__":
    main()
