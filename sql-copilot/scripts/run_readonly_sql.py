import argparse
import json
import os
import re
import sqlite3
import sys
from urllib.parse import quote


FORBIDDEN_PATTERN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|REPLACE\s+INTO|TRUNCATE|VACUUM|PRAGMA)\b",
    re.IGNORECASE,
)


def is_safe_readonly_sql(sql: str) -> tuple[bool, str]:
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        return False, "Empty SQL query."
    if ";" in cleaned:
        return False, "Multiple SQL statements are not allowed."
    if FORBIDDEN_PATTERN.search(cleaned):
        return False, "Only read-only SELECT or CTE queries are permitted."
    first_word = cleaned.split()[0].upper()
    if first_word not in ("SELECT", "WITH", "EXPLAIN"):
        return False, f"Statement starting with '{first_word}' is not allowed."
    return True, cleaned


def connect_readonly(db_path: str) -> sqlite3.Connection:
    abs_path = os.path.abspath(db_path)
    uri = f"file:{quote(abs_path)}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def get_schema(conn: sqlite3.Connection) -> list[dict]:
    cur = conn.cursor()
    cur.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' ORDER BY name;"
    )
    rows = cur.fetchall()
    schema = []
    for obj_type, name, ddl in rows:
        cur.execute(f'PRAGMA table_info("{name}");')
        cols = [
            {"cid": r[0], "name": r[1], "type": r[2], "notnull": bool(r[3]), "pk": bool(r[5])}
            for r in cur.fetchall()
        ]
        schema.append({"type": obj_type, "name": name, "columns": cols, "sql": ddl})
    return schema


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect SQLite schema or run read-only SQL.")
    parser.add_argument("--db", required=True, help="Relative path to SQLite database file.")
    parser.add_argument("--schema", action="store_true", help="Print database schema and exit.")
    parser.add_argument("--sql", default=None, help="Read-only SELECT/WITH SQL query to run.")
    args = parser.parse_args()

    if not os.path.exists(args.db):
        print(json.dumps({"error": f"Database not found: {args.db}"}), file=sys.stderr)
        return 1

    conn = connect_readonly(args.db)
    try:
        if args.schema:
            print(json.dumps({"database": args.db, "schema": get_schema(conn)}, indent=2))
            return 0

        if not args.sql:
            print(json.dumps({"error": "Provide --schema or --sql."}), file=sys.stderr)
            return 1

        ok, info = is_safe_readonly_sql(args.sql)
        if not ok:
            print(json.dumps({"error": info}), file=sys.stderr)
            return 1

        cur = conn.cursor()
        cur.execute(info)
        col_names = [desc[0] for desc in cur.description] if cur.description else []
        fetched = cur.fetchall()
        records = [dict(zip(col_names, row)) for row in fetched]
        print(json.dumps({"sql": info, "row_count": len(records), "rows": records}, indent=2))
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
