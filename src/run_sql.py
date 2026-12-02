"""Run one or more of the project's .sql files against the Spirit database.

Examples
    python src/run_sql.py sql/sql_14_*.sql                 # print the result
    python src/run_sql.py sql/sql_40_*.sql --csv out.csv   # also save it as CSV
    python src/run_sql.py --check                          # confirm every column the SQL library uses exists

Each file is sent to SQL Server as one batch, so the DECLARE lines at the top of some files work as written.
"""
import argparse
import glob
import re
import sys
from pathlib import Path

import pandas as pd

from db_connect import get_connection

ROOT = Path(__file__).resolve().parents[1]


def run_file(conn, path: Path) -> pd.DataFrame:
    cur = conn.cursor()
    cur.execute(path.read_text())
    while cur.description is None:  # skip the empty results of DECLARE/SET statements
        if not cur.nextset():
            return pd.DataFrame()
    cols = [c[0] for c in cur.description]
    return pd.DataFrame.from_records(cur.fetchall(), columns=cols)


def check_columns(conn) -> int:
    """Every [Column] named in sql/COLUMN_MAP.md must exist in the financial tables."""
    mapping = (ROOT / "sql" / "COLUMN_MAP.md").read_text()
    wanted = re.findall(r"\|\s*`[A-Z_]+`\s*\|\s*(\w+)\s*\|\s*`([^`]+)`", mapping)
    have = pd.read_sql(
        "SELECT TABLE_NAME, COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
        "WHERE TABLE_NAME IN ('Income_Statement','Balance_Sheet','Cash_Flow')", conn)
    have = set(zip(have.TABLE_NAME, have.COLUMN_NAME))
    missing = [(t, c) for t, c in wanted if (t, c) not in have]
    for t, c in missing:
        print(f"MISSING  {t}.{c}  -> find the real name in SSMS and update the .sql files that use it")
    print(f"{len(wanted) - len(missing)} of {len(wanted)} mapped columns found.")
    return 1 if missing else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*", help="one or more .sql files (wildcards allowed)")
    p.add_argument("--csv", help="save the result of a single query to this CSV file")
    p.add_argument("--check", action="store_true", help="verify the column names in sql/COLUMN_MAP.md")
    args = p.parse_args()

    with get_connection() as conn:
        if args.check:
            return check_columns(conn)
        paths = [Path(f) for pattern in args.files for f in sorted(glob.glob(pattern))]
        if not paths:
            p.error("no .sql files matched")
        for path in paths:
            df = run_file(conn, path)
            print(f"\n=== {path.name}: {len(df)} rows")
            print(df.to_string(max_rows=40))
            if args.csv and len(paths) == 1:
                df.to_csv(args.csv, index=False)
                print("saved", args.csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
