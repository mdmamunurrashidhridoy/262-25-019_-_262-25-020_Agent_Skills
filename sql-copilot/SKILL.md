---
name: sql-copilot
description: Inspects SQLite database schemas and executes strictly read-only SELECT or WITH queries, returning structured JSON results and plain-language explanations. Use when a user asks questions about data in a .db or .sqlite file, wants table schemas inspected, or asks for SQL queries on a local SQLite database.
---

# SQL Co-pilot

## Rules
- Never execute INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, ATTACH, REPLACE, TRUNCATE, or PRAGMA mutations.
- Never modify the database file; always open in read-only mode.
- Never invent query results or column names not present in the inspected schema.
- Use only relative paths from the project root directory (the folder containing `sql-copilot/`).
- Never duplicate path prefixes (e.g., never run `sql-copilot/scripts/sql-copilot/scripts/run_readonly_sql.py`).
- Never hardcode personal OS-specific paths or harness-specific tool names.

## Workflow
1. Check the current directory (`pwd`) to confirm you are in the project root folder containing `sql-copilot/`, then inspect the database schema first using:
   ```bash
   python3 sql-copilot/scripts/run_readonly_sql.py --db "<path/to/database.sqlite>" --schema
   ```
2. Write one SELECT or WITH query using only the tables and columns in that schema. If the question is ambiguous, ask the user before querying.
3. Run the query with the same script:
   ```bash
   python3 sql-copilot/scripts/run_readonly_sql.py --db "<path/to/database.sqlite>" --sql "<SELECT query>"
   ```
   On Windows, use `python` instead of `python3`.
4. If the script returns an error, correct the query and retry once. If it fails again, show the error and stop. Never answer by another route or from memory.
5. Report the SQL used, the returned rows and a short plain-language explanation. Then stop.

## Setup
Requires Python 3.10+. No extra packages.
