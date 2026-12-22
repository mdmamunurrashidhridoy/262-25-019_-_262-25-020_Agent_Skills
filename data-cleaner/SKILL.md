---
name: data-cleaner
description: Profiles tabular CSV/Excel files for missing values, duplicate rows, and numeric outliers (IQR method), then writes a cleaned copy without modifying the original file. Use when a user asks to clean, audit, deduplicate, handle missing values, or check data quality on a CSV or XLSX dataset.
---

# Data Cleaner

## Rules
- Never overwrite, modify, or delete the original input file.
- Never invent or impute synthetic values unless explicitly requested; default to dropping exact duplicate rows and reporting missing values and IQR outliers clearly.
- Use only relative paths from the project root directory (the folder containing `data-cleaner/`).
- Never duplicate path prefixes (e.g., never run `data-cleaner/scripts/data-cleaner/scripts/clean_data.py`).
- Never hardcode personal OS-specific paths or harness-specific tool names.

## Workflow
1. Check the current directory (`pwd`) to confirm you are in the project root folder containing `data-cleaner/`, and verify the target CSV or XLSX file path provided by the user.
2. Run the profiler and cleaner script once from the project root directory (use `python3` or the workspace Python interpreter if `python` is unavailable):
   ```bash
   python3 data-cleaner/scripts/clean_data.py --input "<path/to/file.csv>" --output "<path/to/cleaned_file.csv>"
   ```
   On Windows, use `python` instead of `python3`. The output path must differ from the input path. For a specific Excel sheet, add `--sheet "<sheet name>"`.
3. Read the JSON printed by the script. If it reports an error or fails, show the error message and stop.
4. Report only values from that JSON: initial and final shape, duplicates removed, missing values per column, IQR outliers per column, and the output path. Ignore outlier counts for ID columns, which are not meaningful.
5. Stop. Do not change the data further unless the user asks.

## Setup
Requires Python 3.10+. Install once: `python3 -m pip install -r data-cleaner/requirements.txt`
