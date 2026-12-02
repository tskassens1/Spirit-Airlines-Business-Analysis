# Data sources and how to reproduce the project

The raw data is about 2 GB, so it is **not** stored in this repository. This page explains where each file came from,
how it was prepared and loaded into SQL Server, and how to rerun the analysis.

## 1. Sources

| Data | Source | Coverage used | Notes |
|---|---|---|---|
| Flight records | U.S. Bureau of Transportation Statistics, TranStats: **Airline On-Time Performance Data → Reporting Carrier On-Time Performance (1987–present)** — [table list and download](https://www.transtats.bts.gov/Tables.asp?QO_VQ=EFD) | January 2021 – May 2026; carriers AA, F9, G4, NK | Downloaded one month at a time as CSV with the columns listed below |
| Financial statements | Each airline's annual report (Form 10-K), filed with the SEC — [EDGAR company search](https://www.sec.gov/edgar/search/) | Up to fiscal 2011–2025 per airline (AAL, ALGT, SAVE, ULCC) | Income statement, balance sheet and cash flow statement, entered one row per airline per fiscal year, in USD millions |

**BTS columns downloaded:** QUARTER, FL_DATE, OP_UNIQUE_CARRIER, TAIL_NUM, OP_CARRIER_FL_NUM, ORIGIN, DEST, CRS_DEP_TIME,
DEP_TIME, DEP_DELAY, TAXI_OUT, WHEELS_OFF, WHEELS_ON, TAXI_IN, CRS_ARR_TIME, ARR_TIME, ARR_DELAY, CANCELLED,
CANCELLATION_CODE, DIVERTED, CRS_ELAPSED_TIME, ACTUAL_ELAPSED_TIME, AIR_TIME, FLIGHTS, DISTANCE, CARRIER_DELAY,
WEATHER_DELAY, NAS_DELAY, SECURITY_DELAY, LATE_AIRCRAFT_DELAY, FIRST_DEP_TIME, TOTAL_ADD_GTIME, LONGEST_ADD_GTIME,
DIV_AIRPORT_LANDINGS, DIV_REACHED_DEST, DIV_ACTUAL_ELAPSED_TIME, DIV_ARR_DELAY, DIV_DISTANCE.

## 2. Preparation (before loading)

| Step | What we did | Why |
|---|---|---|
| Keep four carriers | Kept American (AA), Frontier (F9), Allegiant (G4) and Spirit (NK); removed every other carrier | Matches the four companies with financial statements |
| Merge and trim | Merged the monthly files into yearly files and dropped unused columns such as DEP_DELAY_NEW | One consistent set of columns for every month |
| Replace bad source files | Replaced mislabeled or incomplete months: Nov 2025 was a copy of Oct, Apr 2024 a copy of Mar, Feb 2022 a copy of Jan, Jul 2023 had only 4 days, Jan 2022 had been re-saved in Excel. Diversion-airport fields are missing for Mar–May 2022 | Duplicated months would double-count flights and hide seasonal patterns |
| Map carrier to ticker | AA = AAL, F9 = ULCC, G4 = ALGT, NK = SAVE; trimmed and upper-cased | Lets flights join to the financial tables |
| Rename columns | Renamed BTS fields to readable names (e.g. ARR_DELAY → Arrival_Delay) | See [data_dictionary.md](data_dictionary.md) |

The prepared files the team worked from (kept in the team's Google Drive, not in this repo):

| File | Size |
|---|---|
| BTS_2021_Four_Airlines.csv | 215 MB |
| Jan2022_filtered.csv … May2022_filtered.csv (5 files) | 83 MB total |
| Jun-Dec2022_filtered.csv | 135 MB |
| T_ONTIME_REPORTING_2023_merged.csv | 225 MB |
| T_ONTIME_REPORTING_2024_merged.csv | 235 MB |
| T_ONTIME_REPORTING_2025_merged.csv | 244 MB |
| T_ONTIME_REPORTING_JAN_MAY_26_merged.csv | 96 MB |
| fin_preped.csv | 831 MB |
| Data Dictionary.xlsx | 26 KB |

## 3. Loading into SQL Server

The data lives in the database **`Spirit`** on the course's Microsoft SQL Server 2022 instance (reachable on the Utah
Tech campus network or VPN). It holds 10 tables plus `sysdiagrams`; the `Flights` table has about 7.7 million rows.
Keys and relationships are listed in [data_dictionary.md](data_dictionary.md#relationships).

> **To complete:** describe how the CSV files were imported (for example the SSMS *Import Flat File* wizard or
> `BULK INSERT`), who ran it, and the row count of each table after the load. The team notebook does not record this step.

To check a load, run this in SSMS:

```sql
SELECT t.name AS table_name, SUM(p.rows) AS row_count
FROM sys.tables t
JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
GROUP BY t.name
ORDER BY t.name;
```

## 4. Rerunning the analysis

1. **Install** Python 3.10+ and the *ODBC Driver 18 for SQL Server*, then run `pip install -r requirements.txt`.
2. **Connect** to the Utah Tech VPN and set your connection details:
   ```bash
   # macOS / Linux
   export SPIRIT_SQL_SERVER="<server name from SSMS>"
   export SPIRIT_SQL_USER="<your SQL login>"      # leave unset for Windows authentication
   # Windows PowerShell
   $env:SPIRIT_SQL_SERVER = "<server name from SSMS>"
   ```
3. **Test the connection:** `python src/db_connect.py`
4. **Check the column names** the SQL library expects: `python src/run_sql.py --check`
5. **Run the notebook** `notebooks/Spirit_Notebook.ipynb` from top to bottom (Jupyter, or Colab connected to a local
   runtime), or run `python src/spirit_analysis.py`.
6. **Run any single query** with `python src/run_sql.py sql/sql_40_*.sql`, or open the file in SSMS.

Samples are reproducible: the SQL uses `CHECKSUM`-based sampling with a fixed sort order, and the Python models use
`random_state=42`, so a rerun on the same database returns the same results.

## 5. Known data limitations

- Flight data is domestic only; the financial statements are consolidated, including international operations (mainly
  American).
- Spirit's non-ticket revenue is missing for 2018–2024 and its capital spending for 2020–2024; American's 2023 balance
  sheet is missing.
- No fares, load factor, fuel prices, fleet size or customer-satisfaction data were collected.
- January–May 2026 flights are in the database but excluded from the analysis (no 2026 financial statements).
