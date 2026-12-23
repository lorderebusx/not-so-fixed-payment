"""Run a SQL file against the loan database and print the results.

Usage:  uv run python analysis/runSql.py sql/firstLook.sql
"""

import sys
from pathlib import Path

import duckdb

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "mortgage.duckdb"


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run python analysis/runSql.py sql/yourQuery.sql")
    if not DB_PATH.exists():
        sys.exit("No database yet. Run analysis/loadLoans.py first.")

    # Lets Windows print the table borders.
    sys.stdout.reconfigure(encoding="utf-8")
    sql = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    if not sql.strip():
        sys.exit(f"{sys.argv[1]} is empty. Was it saved?")

    # Read-only, so a query can never change the data by accident.
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        for statement in con.extract_statements(sql):
            result = con.sql(statement.query)
            if result is not None:
                result.show(max_rows=100, max_width=200)


if __name__ == "__main__":
    main()
