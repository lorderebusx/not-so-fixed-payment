"""Load one year of Freddie Mac loans for one state into DuckDB.

Usage:  uv run python analysis/load_loans.py 2022

Reads the zip files in data/raw/freddie_mac/ without unzipping them by hand, and
writes two tables to data/processed/mortgage.duckdb:

  loans     one row per loan, as it looked when it was made
  payments  one row per loan per month

Each run rebuilds both tables. Only totals are printed, never loan records.
"""

import argparse
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw" / "freddie_mac"
DB_PATH = ROOT / "data" / "processed" / "mortgage.duckdb"

# Column order from Freddie Mac's user guide, July 2026 layout. The files have no
# header row. Older downloads use a different order, so the column count is checked.
ORIG_COLUMNS = """
credit_score first_payment_date first_time_homebuyer maturity_date msa mi_percent
units occupancy cltv dti original_balance ltv interest_rate channel
prepayment_penalty amortization_type state property_type postal_code loan_id
purpose term_months borrowers seller super_conforming pre_harp_loan_id
special_program harp valuation_method interest_only vantage_score
""".split()

PERF_COLUMNS = """
loan_id period balance delinquency_status loan_age months_remaining
defect_settlement_date modified zero_balance_code zero_balance_date interest_rate
non_interest_balance last_paid_due_date mi_recoveries net_sales_proceeds
non_mi_recoveries total_expenses legal_costs maintenance_costs taxes_and_insurance
misc_expenses actual_loss cumulative_modification_cost step_rate payment_deferral
estimated_ltv zero_balance_removal_balance delinquent_accrued_interest
disaster_delinquency assistance_plan modification_cost interest_bearing_balance
mi_canceled servicer cramdown_costs
""".split()

STATE = ORIG_COLUMNS.index("state")
LOAN_ID = ORIG_COLUMNS.index("loan_id")

# NULLIF turns Freddie Mac's "not available" codes, such as 9999, into real blanks.
LOANS_SQL = """
CREATE OR REPLACE TABLE loans AS
SELECT
    loan_id,
    quarter,
    state,
    NULLIF(left(postal_code, 3), '000')            AS zip3,
    msa,
    strptime(first_payment_date, '%Y%m')::DATE     AS first_payment_date,
    NULLIF(credit_score::INTEGER, 9999)            AS credit_score,
    NULLIF(vantage_score::INTEGER, 9999)           AS vantage_score,
    NULLIF(dti::INTEGER, 999)                      AS dti,
    NULLIF(ltv::INTEGER, 999)                      AS ltv,
    NULLIF(cltv::INTEGER, 999)                     AS cltv,
    NULLIF(mi_percent::INTEGER, 999)               AS mi_percent,
    original_balance::DOUBLE                       AS original_balance,
    interest_rate::DOUBLE                          AS interest_rate,
    term_months::INTEGER                           AS term_months,
    NULLIF(units::INTEGER, 99)                     AS units,
    NULLIF(borrowers::INTEGER, 99)                 AS borrowers,
    NULLIF(first_time_homebuyer, '9')              AS first_time_homebuyer,
    NULLIF(occupancy, '9')                         AS occupancy,
    NULLIF(property_type, '99')                    AS property_type,
    NULLIF(purpose, '9')                           AS purpose,
    NULLIF(channel, '9')                           AS channel
FROM raw_loans
"""

# delinquency_status is mostly a number of months, but RA means the lender has taken
# the home and XX means not available. TRY_CAST leaves months_late blank for both.
PAYMENTS_SQL = """
CREATE OR REPLACE TABLE payments AS
SELECT
    loan_id,
    strptime(period, '%Y%m')::DATE                 AS month,
    delinquency_status,
    TRY_CAST(delinquency_status AS INTEGER)        AS months_late,
    loan_age::INTEGER                              AS loan_age,
    balance::DOUBLE                                AS balance,
    interest_rate::DOUBLE                          AS interest_rate,
    zero_balance_code,
    strptime(zero_balance_date, '%Y%m')::DATE      AS zero_balance_date,
    modified,
    payment_deferral,
    disaster_delinquency,
    assistance_plan
FROM raw_payments
"""


def find_files(zip_path: Path, year: int, temp_dir: Path, found: dict) -> None:
    """Record where each quarter's files are, looking inside nested zips too."""
    pattern = re.compile(rf"(orig|perf)_{year}Q([1-4])\.txt", re.IGNORECASE)
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            name = member.rsplit("/", 1)[-1]
            match = pattern.fullmatch(name)
            if match:
                key = (match[1].lower(), int(match[2]))
                found.setdefault(key, (zip_path, member))
            elif name.lower().endswith(".zip") and str(year) in name:
                inner = temp_dir / f"{len(list(temp_dir.iterdir()))}.zip"
                with archive.open(member) as source, inner.open("wb") as target:
                    shutil.copyfileobj(source, target)
                find_files(inner, year, temp_dir, found)


def keep_lines(source, target: Path, columns: list[str], wanted) -> tuple[int, int]:
    """Copy the lines that pass `wanted` to a text file. Returns (read, kept)."""
    zip_path, member = source
    read = kept = 0
    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as lines, target.open("wb") as out:
            for line in lines:
                read += 1
                if read == 1 and line.count(b"|") + 1 != len(columns):
                    sys.exit(
                        f"{member} has {line.count(b'|') + 1} columns, but the July 2026 "
                        f"layout has {len(columns)}. Nothing was loaded."
                    )
                if wanted(line):
                    out.write(line)
                    kept += 1
    return read, kept


def create_raw_view(con, view: str, pattern: str, columns: list[str]) -> None:
    """Point DuckDB at the filtered text files, reading every column as text."""
    types = ", ".join(f"'{name}': 'VARCHAR'" for name in columns)
    path = pattern.replace("'", "''")
    con.execute(f"""
        CREATE TEMP VIEW {view} AS
        SELECT *, regexp_extract(filename, '(\\d{{4}}Q[1-4])\\.txt$', 1) AS quarter
        FROM read_csv('{path}', delim='|', header=false,
                      quote='', escape='', nullstr='', filename=true,
                      columns={{{types}}})
    """)


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Freddie Mac loans into DuckDB.")
    parser.add_argument("year", type=int, help="year the loans were made, such as 2022")
    parser.add_argument("--state", default="TX", help="two-letter state (default: TX)")
    args = parser.parse_args()
    state = args.state.upper().encode()

    zips = sorted(RAW_DIR.glob("*.zip"))
    if not zips:
        sys.exit(f"No zip files found in {RAW_DIR}")

    with tempfile.TemporaryDirectory() as temp:
        zip_dir, text_dir = Path(temp) / "zips", Path(temp) / "text"
        zip_dir.mkdir()
        text_dir.mkdir()

        print("Looking inside the zip files...", flush=True)
        found: dict = {}
        for zip_path in zips:
            find_files(zip_path, args.year, zip_dir, found)
        missing = [
            f"{kind}_{args.year}Q{q}.txt"
            for q in range(1, 5)
            for kind in ("orig", "perf")
            if (kind, q) not in found
        ]
        if missing:
            sys.exit(f"Could not find: {', '.join(missing)}. Nothing was loaded.")

        for q in range(1, 5):
            label = f"{args.year}Q{q}"
            loan_ids = set()

            def in_state(line: bytes) -> bool:
                fields = line.split(b"|")
                if fields[STATE] != state:
                    return False
                loan_ids.add(fields[LOAN_ID])
                return True

            def in_loans(line: bytes) -> bool:
                return line.split(b"|", 1)[0] in loan_ids

            read, kept = keep_lines(
                found["orig", q], text_dir / f"orig_{label}.txt", ORIG_COLUMNS, in_state
            )
            print(f"{label}: kept {kept:,} of {read:,} loans", flush=True)
            read, kept = keep_lines(
                found["perf", q], text_dir / f"perf_{label}.txt", PERF_COLUMNS, in_loans
            )
            print(f"{label}: kept {kept:,} of {read:,} monthly rows", flush=True)

        print("Building the database...", flush=True)
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with duckdb.connect(str(DB_PATH)) as con:
            folder = text_dir.as_posix()
            create_raw_view(con, "raw_loans", f"{folder}/orig_*.txt", ORIG_COLUMNS)
            create_raw_view(con, "raw_payments", f"{folder}/perf_*.txt", PERF_COLUMNS)
            con.execute("BEGIN")
            con.execute(LOANS_SQL)
            con.execute(PAYMENTS_SQL)
            con.execute("COMMIT")
            loans = con.execute("SELECT count(*) FROM loans").fetchone()[0]
            payments = con.execute("SELECT count(*) FROM payments").fetchone()[0]

    print(f"Done. {loans:,} loans and {payments:,} monthly rows are in {DB_PATH}")


if __name__ == "__main__":
    main()
