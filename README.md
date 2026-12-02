# Spirit Airlines: Operational Performance and Financial Distress

**ISA 4060 Big Data Analytics · Utah Tech University · Fall 2026 · Dr. David Olsen**

Did Spirit Airlines go bankrupt because it ran a bad operation, or because its finances failed? This project compares
Spirit with American (AAL), Frontier (ULCC) and Allegiant (ALGT). It combines **7.1 million domestic flights
(2021–2025)** from the Bureau of Transportation Statistics with each airline's **annual income statement, balance
sheet and cash flow statement**, stored in Microsoft SQL Server and analyzed with **57 SQL queries** and
**30 Python routines**.

**Answer:** the failure was financial, not operational. Spirit's on-time rate rose to 78.59% in 2025, the best of the four
airlines, while its net margin fell to −72.71%. By 2025 its cash covered only 21.8 days of operating costs.

![Spirit on-time rate vs. net profit margin, 2021–2025](outputs/charts/r8_chart_spirit_on_time_rate_vs_net_profit_margin_1.png)

## Team

Kane Addison · Theisen Kassens · Tim Leshukov · Tasia Shibuya · Jordyn Talbot

> This is **Theisen Kassens's** personal copy of the team repository, as the project requires. Each team member keeps a
> complete copy of their own.

## Research question and hypotheses

| | Hypothesis | Result |
|---|---|---|
| **H1** | Airlines with higher cancellation and delay rates have lower profit margins and revenue | **Not supported.** Delay rate vs. net margin r = +0.385, the opposite sign; no test significant after the Holm correction |
| **H2** | Airlines with higher on-time performance have higher profit margins | **Not supported.** On-time rate vs. net margin r = −0.386; within airline and year, vs. operating margin r = −0.604 |

## Key findings

1. **Operations were not the problem.** Spirit's arrival delays matched American's and were slightly better than
   Frontier's and Allegiant's (ANOVA, Kruskal-Wallis). Its carrier-caused share of cancellations fell from 71.8% (2021)
   to 11.9% (2025).
2. **Cash ran out.** Days of cash fell from 159.9 (2021) to 21.8 (2025), and free cash flow was negative every year
   from 2020 to 2025, −$2.38B in total.
3. **The low-cost advantage disappeared.** Labor took 31.6% of Spirit's operating costs, close to American's 33.0% and
   well above Frontier's 26.2%.
4. **Leverage built up for years.** Debt including leases nearly doubled from 2019 to 2023, and retained earnings swung
   by $4.79B into a deficit.
5. **Delays start on the ground and build through the day.** Taxi-out time drives arrival delay, and a late previous
   leg makes the next flight 4.8× as likely to be late.
6. **Bankruptcy did not hurt operations.** Spirit's improvement after the November 2024 filing was no different from
   Frontier's over the same period (difference-in-differences, p = 0.23).

![Financial health: Altman Z'', current ratio, debt-to-assets, days of cash](outputs/charts/r29_financial_health_charts_altman_z_score_current_ratio_debt_to_asset_1.png)

The full write-up is in [docs/report/Spirit_Written_Report.pdf](docs/report/Spirit_Written_Report.pdf), and the
slides are in [docs/report/Spirit_Presentation.pdf](docs/report/Spirit_Presentation.pdf).

## Repository contents

```
spirit-airlines-analysis/
├── README.md                     this page
├── requirements.txt              Python packages
├── notebooks/
│   └── Spirit_Notebook.ipynb     complete analysis with saved outputs (Methods 1–10, R1–R30, SQL-1–57)
├── src/
│   ├── spirit_analysis.py        the notebook's code as one script, in the same order
│   ├── db_connect.py             SQL Server connection from environment variables (no passwords in code)
│   └── run_sql.py                runs any .sql file and checks column names
├── sql/
│   ├── README.md                 index of all 57 queries with links to their results
│   ├── COLUMN_MAP.md             financial column names used by the queries
│   └── sql_01_… – sql_57_….sql   one T-SQL file per query
├── docs/
│   ├── data_dictionary.md        tables, columns, keys and relationships
│   ├── data_sources_and_reproduction.md   where the data came from and how to rerun everything
│   ├── python_routines.md        index of R1–R30 with links to their charts and output
│   └── report/                   written report and presentation (PDF, plus the original .docx and .pptx)
├── data/
│   └── README.md                 why raw data is not in the repo, and where to get it
└── outputs/
    ├── charts/                   24 charts (PNG)
    ├── results/                  printed output of every routine and query
    └── airline_year_summary.csv  the 20 airline-years behind the main analysis
```

| Project requirement | Where it is |
|---|---|
| Python code | [`notebooks/`](notebooks/), [`src/`](src/) · index: [docs/python_routines.md](docs/python_routines.md) |
| SQL scripts | [`sql/`](sql/) · index: [sql/README.md](sql/README.md) |
| Documentation | [`docs/`](docs/): data dictionary, data sources, report, presentation |
| README | this file |
| Supporting files | [`requirements.txt`](requirements.txt), [`sql/COLUMN_MAP.md`](sql/COLUMN_MAP.md), [`data/README.md`](data/README.md), [`.gitignore`](.gitignore) |
| Project outputs | [`outputs/`](outputs/): charts, result tables, summary CSV |
| Large data files | Not uploaded; sources and reproduction steps in [docs/data_sources_and_reproduction.md](docs/data_sources_and_reproduction.md) |

## Data

| Source | What | Size |
|---|---|---|
| [BTS TranStats — Reporting Carrier On-Time Performance](https://www.transtats.bts.gov/Tables.asp?QO_VQ=EFD) | Every domestic flight by AA, F9, G4 and NK, Jan 2021 – May 2026 | ~7.7M rows (7.1M used, 2021–2025) |
| Airline 10-K filings ([SEC EDGAR](https://www.sec.gov/edgar/search/)) | Annual income statement, balance sheet and cash flow statement | Up to 15 fiscal years per airline |

Everything is loaded into the SQL Server 2022 database `Spirit`: one `Flights` fact table, five lookup tables, an
`Airlines` bridge table and three financial statement tables. See [docs/data_dictionary.md](docs/data_dictionary.md).

## Methods

| # | Technique | What it answered |
|---|---|---|
| 1 | Descriptive statistics | Baseline performance of each airline |
| 2 | Data visualization | Trends, distributions and assumption checks |
| 3 | Correlation (+ fixed-effects regression, R26) | Direct tests of H1 and H2 |
| 4 | Multiple linear regression | What drives Spirit's arrival delay |
| 5 | Logistic regression + gradient boosting | Which flights end up late or cancelled |
| 6 | Time-series decomposition | Whether reliability worsened before bankruptcy |
| 7 | K-means clustering | Which airports behave alike, and how exposed each network is |
| 8 | ANOVA, Kruskal-Wallis, chi-square | Whether the airlines differ in delays and cancellation reasons |
| 9 | Principal component analysis | Whether delay is one problem or several |
| 10 | SQL aggregation | Seasonality and airport performance computed in the database |
| + | Financial ratios and Altman Z'' (R29–R30, SQL-14–53) | When and how Spirit's finances failed |
| + | Difference-in-differences and delay propagation (R27–R28) | Effect of the filing; how delays spread |

## How to run it

```bash
pip install -r requirements.txt            # plus Microsoft ODBC Driver 18 for SQL Server
export SPIRIT_SQL_SERVER="<server name>"   # Windows PowerShell: $env:SPIRIT_SQL_SERVER = "<server name>"
export SPIRIT_SQL_USER="<SQL login>"       # you are prompted for the password
python src/db_connect.py                   # test the connection (Utah Tech VPN required)
python src/run_sql.py sql/sql_40_*.sql     # run one query
jupyter notebook notebooks/Spirit_Notebook.ipynb
```

Full steps are in [docs/data_sources_and_reproduction.md](docs/data_sources_and_reproduction.md). The server name,
login and password are never stored in this repository. Set them as environment variables, or type them when prompted.

## Limitations

The financial analysis rests on 20 airline-years, so those tests have low power. BTS covers domestic flights only, while
the financial statements are consolidated. Some financial line items are missing (Spirit non-ticket revenue 2018–2024,
Spirit capex 2020–2024, American's 2023 balance sheet). Altman Z'' was not designed for airlines, and its trend is
distorted by lease accounting (ASC 842, 2019) and by bankruptcy reclassification in 2025. The results show
associations, not proof of cause and effect.

## Tools

Microsoft SQL Server 2022 · SSMS · Python 3 (pandas, NumPy, SciPy, statsmodels, scikit-learn, matplotlib, seaborn) ·
Jupyter / Google Colab · pyodbc
