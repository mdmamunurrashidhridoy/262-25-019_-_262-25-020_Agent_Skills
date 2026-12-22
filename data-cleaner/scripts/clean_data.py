import argparse
import json
import os
import sys
import pandas as pd


def load_table(path: str, sheet: str | None) -> pd.DataFrame:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        return pd.read_csv(path)
    if ext in (".xlsx", ".xls"):
        return pd.read_excel(path, sheet_name=sheet if sheet else 0)
    raise ValueError(f"Unsupported file extension: {ext}")


def save_table(df: pd.DataFrame, path: str) -> None:
    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        df.to_csv(path, index=False)
    elif ext in (".xlsx", ".xls"):
        df.to_excel(path, index=False)
    else:
        raise ValueError(f"Unsupported output extension: {ext}")


def count_iqr_outliers(df: pd.DataFrame) -> dict[str, int]:
    outliers: dict[str, int] = {}
    numeric_cols = df.select_dtypes(include="number").columns
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 4:
            outliers[col] = 0
            continue
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            outliers[col] = 0
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers[col] = int(((df[col] < lower) | (df[col] > upper)).sum())
    return outliers


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit and clean tabular CSV/Excel data.")
    parser.add_argument("--input", required=True, help="Relative path to input CSV or XLSX.")
    parser.add_argument("--output", required=True, help="Relative path for cleaned output file.")
    parser.add_argument("--sheet", default=None, help="Optional Excel sheet name.")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(json.dumps({"error": f"Input file not found: {args.input}"}), file=sys.stderr)
        return 1

    df = load_table(args.input, args.sheet)
    initial_rows, initial_cols = df.shape
    missing_before = {col: int(cnt) for col, cnt in df.isna().sum().items() if int(cnt) > 0}
    outliers_before = count_iqr_outliers(df)

    deduped = df.drop_duplicates().copy()
    duplicates_removed = int(initial_rows - len(deduped))
    missing_after = {col: int(cnt) for col, cnt in deduped.isna().sum().items() if int(cnt) > 0}

    save_table(deduped, args.output)

    report = {
        "input_file": args.input,
        "output_file": args.output,
        "initial_shape": {"rows": int(initial_rows), "columns": int(initial_cols)},
        "final_shape": {"rows": int(len(deduped)), "columns": int(len(deduped.columns))},
        "duplicates_removed": duplicates_removed,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "iqr_outliers_detected": outliers_before,
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
