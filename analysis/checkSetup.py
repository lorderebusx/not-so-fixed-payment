"""Check that Python, DuckDB and pandas work together. Uses no project data."""

import sys

import duckdb
import pandas as pd


def main() -> None:
    loans = pd.DataFrame({"state": ["TX", "TX", "OK"], "balance": [200, 300, 150]})

    # DuckDB can query a pandas DataFrame by its variable name.
    result = duckdb.sql(
        "SELECT state, count(*) AS n FROM loans GROUP BY state ORDER BY state"
    ).fetchall()
    if result != [("OK", 1), ("TX", 2)]:
        sys.exit(f"Setup problem: unexpected query result {result}")

    print(f"Python {sys.version.split()[0]}")
    print(f"DuckDB {duckdb.__version__}")
    print(f"pandas {pd.__version__}")
    print("Setup works.")


if __name__ == "__main__":
    main()
