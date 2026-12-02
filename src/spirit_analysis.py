"""Spirit Airlines analysis: full notebook code as one script.

Exported from notebooks/Spirit_Notebook.ipynb. Cells run top to bottom and share variables,
so run the whole file (or use the notebook). Notebook shell commands such as %pip are commented out;
install packages with `pip install -r requirements.txt` instead.

Connection: set SPIRIT_SQL_SERVER (and connect to the Utah Tech VPN) before running.
"""
from IPython.display import display, Markdown  # notebooks provide display() automatically


# ==============================================================================
# SQL Server ↔ Jupyter connectivity test and analytical methods
# ==============================================================================
# %pip install -q pyodbc pandas


# ==============================================================================
# 2. Check installed SQL Server drivers
# ==============================================================================
import pyodbc
import pandas as pd

sql_drivers = [d for d in pyodbc.drivers() if "SQL Server" in d]
print("Available SQL Server ODBC drivers:", sql_drivers)
if not sql_drivers:
    raise RuntimeError("No SQL Server ODBC driver found. Install Microsoft ODBC Driver 18 for SQL Server on Windows, then restart the notebook kernel.")
DRIVER = next((d for d in reversed(sql_drivers) if "ODBC Driver 18" in d), sql_drivers[-1])
print("Using:", DRIVER)


# ==============================================================================
# 3. Set your server and database
# ==============================================================================
import os
from getpass import getpass

SERVER = os.environ.get("SPIRIT_SQL_SERVER", "your-server-name")  # set SPIRIT_SQL_SERVER, or type the server name from SSMS here
DATABASE = "Spirit"             # <-- Change to the database you want to examine
USE_WINDOWS_AUTH = False          # <-- False for SQL Server Authentication

parts = [
    f"DRIVER={{{DRIVER}}}",
    f"SERVER={SERVER}",
    f"DATABASE={DATABASE}",
    "Encrypt=yes",
    "TrustServerCertificate=yes",  # For initial testing only
    "Connection Timeout=10",
]
if USE_WINDOWS_AUTH:
    parts.append("Trusted_Connection=yes")
else:
    user = input("SQL user: ")
    password = getpass("SQL password: ")
    parts.extend([f"UID={{{user}}}", f"PWD={{{password}}}"])

connection_string = ";".join(parts) + ";"
print("Connection settings ready for:", SERVER, "/", DATABASE)


# ==============================================================================
# 4. Connect and verify which SQL Server you reached
# ==============================================================================
try:
    conn = pyodbc.connect(connection_string, autocommit=False)
    cursor = conn.cursor()
    cursor.execute("SELECT @@SERVERNAME AS server_name, DB_NAME() AS database_name, SYSTEM_USER AS login_name, @@VERSION AS version")
    info = cursor.fetchone()
    print("CONNECTED SUCCESSFULLY")
    print("Server:", info.server_name)
    print("Database:", info.database_name)
    print("Login:", info.login_name)
    print("Version:", info.version.splitlines()[0])
except pyodbc.Error as e:
    print("CONNECTION FAILED:", e)
    print("Check SERVER/DATABASE, authentication, VPN, firewall, and that SQL Server permits remote connections.")
    raise


# ==============================================================================
# 5. View the database tables
# ==============================================================================
cursor.execute("""
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_SCHEMA, TABLE_NAME
""")
tables = pd.DataFrame.from_records(cursor.fetchall(), columns=["schema", "table"])
print(f"Found {len(tables)} base tables:")
display(tables)
if tables.empty:
    print("No tables visible. Verify that DATABASE points to the correct database and your login can see its tables.")


# ==============================================================================
# 6. View 5 rows from a table
# ==============================================================================
TABLE_NAME = "Flights"   # <-- Change to one of your tables
SCHEMA = "dbo"          # <-- Change if its schema isn't dbo

if not ((tables["schema"] == SCHEMA) & (tables["table"] == TABLE_NAME)).any():
    print(f"Table {SCHEMA}.{TABLE_NAME} not found in the table list. Pick a name from step 5.")
else:
    # Table names can't be SQL parameters; validate against the inventory above and safely quote identifiers.
    quote = lambda name: "[" + name.replace("]", "]]" ) + "]"
    sql = f"SELECT TOP (5) * FROM {quote(SCHEMA)}.{quote(TABLE_NAME)}"
    cursor.execute(sql)
    column_names = [col[0] for col in cursor.description]
    rows = cursor.fetchall()
    display(pd.DataFrame.from_records(rows, columns=column_names))


# ==============================================================================
# Index of SQL queries (57)
# ==============================================================================

# ==============================================================================
# Index of Python routines (30)
# ==============================================================================

# ==============================================================================
# Method 1 — Descriptive Statistics
# ==============================================================================
# %pip install -q matplotlib numpy
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import display

START_YEAR = 2021
END_YEAR = 2025
SPIRIT_TICKER = 'SAVE'
if 'conn' not in globals():
    raise RuntimeError('Run the SQL Server connection cell above first to define conn.')
plt.rcParams['figure.figsize'] = (9, 5)
pd.set_option('display.max_columns', 40)
print(f'Analysis years: {START_YEAR}–{END_YEAR}')


# ==============================================================================
# R1 · SQL-1 — Airline-year table: flights, delays and cancellations joined to revenue and profit
# ==============================================================================
sql = """
WITH FlightsByYear AS (
 SELECT UPPER(LTRIM(RTRIM(Ticker))) AS Ticker,
        YEAR(Flight_Date) AS [Year],
        COUNT(*) AS Total_Flights,
        SUM(CASE WHEN Cancelled = 1 THEN 1 ELSE 0 END) AS Cancelled_Flights,
        SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND Arrival_Delay IS NOT NULL THEN 1 ELSE 0 END) AS Eligible_Arrivals,
        SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND Arrival_Delay < 15 THEN 1 ELSE 0 END) AS On_Time_Arrivals,
        SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS Delayed_Arrivals,
        AVG(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Arrival_Delay AS float) END) AS Avg_Arrival_Delay,
        STDEV(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Arrival_Delay AS float) END) AS SD_Arrival_Delay,
        MAX(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Arrival_Delay AS float) END) AS Max_Arrival_Delay,
        AVG(CASE WHEN Cancelled = 0 THEN CAST(Departure_Delay AS float) END) AS Avg_Departure_Delay,
        AVG(CASE WHEN Cancelled = 0 THEN CAST(Distance AS float) END) AS Avg_Distance_Miles,
        AVG(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Carrier_Delay AS float) END) AS Avg_Carrier_Delay,
        AVG(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Weather_Delay AS float) END) AS Avg_Weather_Delay
 FROM dbo.Flights
 WHERE Flight_Date >= ? AND Flight_Date < ?
   AND NULLIF(LTRIM(RTRIM(Ticker)), '') IS NOT NULL
 GROUP BY UPPER(LTRIM(RTRIM(Ticker))), YEAR(Flight_Date)
), FinancialByYear AS (
 SELECT UPPER(LTRIM(RTRIM(Ticker))) AS Ticker,
        [Fiscal_Year] AS [Year],
        CAST([Total_operating_revenues] AS float) AS Revenue_Millions,
        CAST([Net_income_loss] AS float) AS Net_Income_Millions,
        CAST([Operating_income_loss] AS float) AS Operating_Income_Millions,
        CAST([Total_operating_expenses] AS float) AS Operating_Expenses_Millions
 FROM dbo.Income_Statement
 WHERE [Fiscal_Year] BETWEEN ? AND ?
)
SELECT f.*, y.Revenue_Millions, y.Net_Income_Millions,
       y.Operating_Income_Millions, y.Operating_Expenses_Millions
FROM FlightsByYear f
LEFT JOIN FinancialByYear y
 ON f.Ticker = y.Ticker AND f.[Year] = y.[Year]
ORDER BY f.Ticker, f.[Year];
"""
# Using cursor.fetchall rather than pandas.read_sql avoids pyodbc/SQLAlchemy compatibility warnings.
cur = conn.cursor()
cur.execute(sql, (f'{START_YEAR}-01-01', f'{END_YEAR+1}-01-01', START_YEAR, END_YEAR))
annual = pd.DataFrame.from_records(cur.fetchall(), columns=[x[0] for x in cur.description])
cur.close()
if annual.empty:
    raise ValueError('No matching rows. Check the selected years, table data, and ticker mapping.')
print('Retrieved', len(annual), 'rows')
display(annual.head(10))


# ==============================================================================
# R2 — Cancellation, delay and on-time rates, profit margins, revenue growth
# ==============================================================================
dups = annual.loc[annual.duplicated(['Ticker', 'Year'], keep=False), ['Ticker','Year']]
if not dups.empty:
    display(dups.drop_duplicates())
    raise ValueError('Duplicate ticker-year matches. Consolidate or correct Income_Statement records first.')

numeric = ['Total_Flights','Cancelled_Flights','Eligible_Arrivals','On_Time_Arrivals',
           'Delayed_Arrivals','Avg_Arrival_Delay','SD_Arrival_Delay','Max_Arrival_Delay',
           'Avg_Departure_Delay','Avg_Distance_Miles','Avg_Carrier_Delay',
           'Avg_Weather_Delay','Revenue_Millions','Net_Income_Millions',
           'Operating_Income_Millions','Operating_Expenses_Millions']
for col in numeric:
    annual[col] = pd.to_numeric(annual[col], errors='coerce')

def safe_div(a, b):
    return a / b.replace(0, np.nan)
annual['Cancellation_Rate'] = 100 * safe_div(annual['Cancelled_Flights'], annual['Total_Flights'])
annual['Delay_Rate'] = 100 * safe_div(annual['Delayed_Arrivals'], annual['Eligible_Arrivals'])
annual['On_Time_Rate'] = 100 * safe_div(annual['On_Time_Arrivals'], annual['Eligible_Arrivals'])
annual['Net_Profit_Margin'] = 100 * safe_div(annual['Net_Income_Millions'], annual['Revenue_Millions'])
annual['Operating_Profit_Margin'] = 100 * safe_div(annual['Operating_Income_Millions'], annual['Revenue_Millions'])
annual['Revenue_Per_BTS_Flight_USD'] = 1e6 * safe_div(annual['Revenue_Millions'], annual['Total_Flights'])
annual['Revenue_Growth_Pct'] = annual.groupby('Ticker')['Revenue_Millions'].pct_change(fill_method=None) * 100
print('Missing financial matches:', annual['Revenue_Millions'].isna().sum())
print('Note: BTS domestic flights and consolidated financial revenue may cover different operations.')
display(annual[['Ticker','Year','Total_Flights','Cancellation_Rate','Delay_Rate','On_Time_Rate',
                'Revenue_Millions','Net_Profit_Margin','Operating_Profit_Margin']].round(2))


# ==============================================================================
# R3 — Spirit annual summary and describe() table
# ==============================================================================
spirit = annual.loc[annual['Ticker'].eq(SPIRIT_TICKER)].sort_values('Year').copy()
if spirit.empty:
    print('No rows found for Spirit ticker', SPIRIT_TICKER, '— inspect annual.Ticker.unique()')
else:
    fields = ['Year','Total_Flights','Cancelled_Flights','Cancellation_Rate','Delay_Rate',
              'On_Time_Rate','Avg_Departure_Delay','Avg_Arrival_Delay','SD_Arrival_Delay',
              'Max_Arrival_Delay','Avg_Distance_Miles','Revenue_Millions','Net_Income_Millions',
              'Net_Profit_Margin','Operating_Profit_Margin']
    display(spirit[fields].round(2))
    print('Total Spirit flights in selected years:', f"{spirit['Total_Flights'].sum():,}")
    print('Spirit annual summary (one observation per year):')
    display(spirit[['Cancellation_Rate','Delay_Rate','On_Time_Rate','Avg_Arrival_Delay',
                    'Revenue_Millions','Net_Profit_Margin']].describe().round(2))
n_flown = spirit['Total_Flights'] - spirit['Cancelled_Flights']
avg_dep = (spirit['Avg_Departure_Delay'] * n_flown).sum() / n_flown.sum()
print(f"Spirit average departure delay (flight-weighted): {avg_dep:.2f} minutes")


# ==============================================================================
# Cell 5 — Compare airlines and summarize relationships
# ==============================================================================

# ==============================================================================
# R4 — Airline-year summary and H1/H2 Pearson correlations
# ==============================================================================
metrics = ['Cancellation_Rate','Delay_Rate','On_Time_Rate','Avg_Arrival_Delay',
           'Revenue_Millions','Net_Profit_Margin','Operating_Profit_Margin']
print('Airline-year summary:')
display(annual.groupby('Ticker')[metrics].agg(['count','mean','std']).round(2))

pairs = [('H1','Cancellation_Rate','Net_Profit_Margin','Negative'),
         ('H1','Delay_Rate','Net_Profit_Margin','Negative'),
         ('H1','Cancellation_Rate','Revenue_Millions','Negative'),
         ('H1','Delay_Rate','Revenue_Millions','Negative'),
         ('H2','On_Time_Rate','Net_Profit_Margin','Positive')]
results = []
for hypothesis, x, y, direction in pairs:
    d = annual[[x,y]].replace([np.inf,-np.inf],np.nan).dropna()
    r = d[x].corr(d[y]) if len(d) >= 3 and d[x].nunique() > 1 and d[y].nunique() > 1 else np.nan
    results.append({'Hypothesis':hypothesis,'X':x,'Y':y,'N_airline_years':len(d),
                    'Pearson_r':r,'Expected':direction,
                    'Direction_matches': (bool(r < 0) if direction == 'Negative' else bool(r > 0)) if pd.notna(r) else None})
correlations = pd.DataFrame(results)
display(correlations.round(3))


# ==============================================================================
# Descriptive statistics across all airline-year observations
# ==============================================================================

# ==============================================================================
# R5 — Mean, median, SD, min, max and range table
# ==============================================================================


metrics = [
    "Cancellation_Rate",
    "Delay_Rate",
    "On_Time_Rate",
    "Avg_Arrival_Delay",
    "Revenue_Millions",
    "Net_Profit_Margin"
]

summary = annual[metrics].agg([
    "mean", "median", "std", "min", "max"
]).T

summary["range"] = summary["max"] - summary["min"]

display(summary.round(2))


# ==============================================================================
# Method 1 - Interpretation — Descriptive Statistics
# ==============================================================================

# ==============================================================================
# Method 2 — Data Visualization
# ==============================================================================

# ==============================================================================
# R6 — Chart: Spirit operational performance by year
# ==============================================================================
# Spirit operational performance over time
if not spirit.empty:
    fig, ax = plt.subplots(figsize=(9,5))
    for col,label in [('Cancellation_Rate','Cancellation rate'),('Delay_Rate','Delayed arrivals'),
                      ('On_Time_Rate','On-time arrivals')]:
        ax.plot(spirit['Year'], spirit[col], marker='o', label=label)
    ax.set(title='Spirit Airlines: operational performance by year', xlabel='Year', ylabel='Rate (%)')
    ax.set_xticks(spirit['Year'])
    ax.grid(alpha=.25)
    ax.legend()
    plt.tight_layout(); plt.show()


# ==============================================================================
# R7 — Charts: Spirit net profit margin and operating revenue
# ==============================================================================
# Spirit annual profit and revenue (separate plots preserve readable units)
if not spirit.empty:
    fig, ax = plt.subplots(figsize=(9,5))
    ax.bar(spirit['Year'].astype(str), spirit['Net_Profit_Margin'])
    ax.axhline(0, linewidth=1, color='black')
    ax.set(title='Spirit Airlines: net profit margin', xlabel='Year', ylabel='Net profit margin (%)')
    plt.tight_layout(); plt.show()

    fig, ax = plt.subplots(figsize=(9,5))
    ax.plot(spirit['Year'], spirit['Revenue_Millions'], marker='o')
    ax.set_xticks(spirit['Year'])
    ax.set(title='Spirit Airlines: annual operating revenue', xlabel='Year', ylabel='Revenue (USD millions)')
    ax.grid(alpha=.25)
    plt.tight_layout(); plt.show()


# ==============================================================================
# R8 — Chart: Spirit on-time rate vs. net profit margin
# ==============================================================================
# Spirit Airlines: operational vs. financial performance

fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(9, 8), sharex=True
)

ax1.plot(
    spirit["Year"],
    spirit["On_Time_Rate"],
    marker="o"
)
ax1.set_title("Spirit Airlines: On-Time Performance")
ax1.set_ylabel("On-Time Arrival Rate (%)")
ax1.grid(alpha=0.3)

ax2.plot(
    spirit["Year"],
    spirit["Net_Profit_Margin"],
    marker="o"
)
ax2.set_title("Spirit Airlines: Net Profit Margin")
ax2.set_xlabel("Year")
ax2.set_ylabel("Net Profit Margin (%)")
ax2.grid(alpha=0.3)

ax2.set_xticks(spirit["Year"])

plt.tight_layout()
plt.show()


# ==============================================================================
# R9 — Chart: on-time arrival rate by airline and year
# ==============================================================================
# All-airline annual comparison of on-time arrivals
pivot = annual.pivot(index='Year', columns='Ticker', values='On_Time_Rate')
ax = pivot.plot(kind='bar', figsize=(10,5))
ax.set(title='On-time arrival rates by airline and year', xlabel='Year', ylabel='On-time arrivals (%)')
ax.legend(title='Ticker')
plt.tight_layout(); plt.show()


# ==============================================================================
# R10 — H1/H2 scatter plots with trend lines and Pearson r
# ==============================================================================
# H1 and H2 scatterplots with trend lines and Pearson r

def relationship_plot(df, x, y, hypothesis, xlabel, ylabel):
    d = df[['Ticker','Year',x,y]].replace([np.inf,-np.inf], np.nan).dropna()
    fig, ax = plt.subplots(figsize=(9,5))
    for ticker, group in d.groupby('Ticker'):
        ax.scatter(group[x], group[y], label=ticker, s=60, alpha=.8)
    r = np.nan
    if len(d) >= 3 and d[x].nunique() > 1 and d[y].nunique() > 1:
        xv = d[x].to_numpy(dtype=float)
        yv = d[y].to_numpy(dtype=float)
        slope, intercept = np.polyfit(xv, yv, 1)
        line_x = np.linspace(xv.min(), xv.max(), 100)
        ax.plot(line_x, slope*line_x + intercept, linestyle='--', color='black', label='Trend line')
        r = d[x].corr(d[y])
    ax.set(title=f'{hypothesis}: {xlabel} vs. {ylabel} | r={r:.2f}, n={len(d)}',
           xlabel=xlabel, ylabel=ylabel)
    ax.legend(title='Airline')
    ax.grid(alpha=.2)
    plt.tight_layout(); plt.show()

# H1 — Test cancellation and arrival delay rates separately against BOTH financial outcomes.
for field, label in [('Cancellation_Rate','Cancellation rate (%)'),('Delay_Rate','Delayed arrivals (%)')]:
    relationship_plot(annual,field,'Net_Profit_Margin','H1',label,'Net profit margin (%)')
    relationship_plot(annual,field,'Revenue_Millions','H1',label,'Operating revenue (USD millions)')

# H2 — On-time performance against net profit margin.
relationship_plot(annual,'On_Time_Rate','Net_Profit_Margin',
                  'H2','On-time arrivals (%)','Net profit margin (%)')


# ==============================================================================
# Arrival-delay histogram for Spirit
# ==============================================================================

# ==============================================================================
# R11 · SQL-2 — Spirit arrival-delay histogram
# ==============================================================================
if not spirit.empty:
    delay_sql = """
    SELECT CAST(Arrival_Delay AS float) AS Arrival_Delay
    FROM dbo.Flights
    WHERE UPPER(LTRIM(RTRIM(Ticker))) = ?
      AND Flight_Date >= ? AND Flight_Date < ?
      AND Cancelled = 0 AND Diverted = 0 AND Arrival_Delay IS NOT NULL
    """
    cur = conn.cursor()
    cur.execute(delay_sql, (SPIRIT_TICKER,f'{START_YEAR}-01-01',f'{END_YEAR+1}-01-01'))
    delays = np.array([float(row[0]) for row in cur], dtype=float)
    cur.close()
    if len(delays):
        fig, ax = plt.subplots(figsize=(9,5))
        ax.hist(np.clip(delays,-60,240),bins=60)
        ax.set(title='Spirit: arrival delay distribution (display clipped to -60 to 240 minutes)',
               xlabel='Arrival delay (minutes)', ylabel='Flight count')
        plt.tight_layout();plt.show()
        print('Observations:',len(delays), 'mean:', round(delays.mean(),2),
              'sample std:',round(delays.std(ddof=1),2), 'maximum:',round(delays.max(),2))


# ==============================================================================
# Method 2 - Interpretation - Data Visualization
# ==============================================================================

# ==============================================================================
# Method 3 - Correlation Analysis
# ==============================================================================

# ==============================================================================
# R12 · SQL-3, SQL-4 — Correlation tests (pooled, within airline, within airline + year) and charts
# ==============================================================================
# %pip install -q scipy seaborn matplotlib pandas numpy sqlalchemy
import numpy as np, pandas as pd
from scipy import stats
from sqlalchemy import text
import matplotlib.pyplot as plt, seaborn as sns

FLIGHTS = "dbo.Flights"
INCOME  = "dbo.Income_Statement"
FY    = "[Fiscal_Year]"
REV   = "[Total_operating_revenues]"
NET   = "[Net_income_loss]"
OPINC = "[Operating_income_loss]"
ALPHA   = 0.05
engine = conn

# =====================================================================
# 3. SQL QUERIES
# =====================================================================
# Query 1: summarize the flights, one row per airline per year.
flights_sql = f"""
WITH f AS (
    SELECT Ticker                       AS ticker,        -- airline stock ticker (AAL, ALGT, SAVE, ULCC)
           Flight_Date                  AS fl_date,       -- date of the flight
           ISNULL(Cancelled, 0)         AS cancelled,     -- 1 = cancelled (blank counts as not cancelled)
           ISNULL(Diverted, 0)          AS diverted,      -- 1 = diverted to another airport
           Arrival_Delay                AS arr_delay      -- minutes late at arrival (negative = early)
    FROM {FLIGHTS}
)
SELECT ticker, YEAR(fl_date) AS fiscal_year,
       COUNT(*)                                                                             AS flights,            -- all scheduled flights
       COUNT(DISTINCT MONTH(fl_date))                                                       AS months_present,     -- how many months of data we have that year
       SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END)                                       AS cancelled_flights,  -- flights cancelled
       SUM(CASE WHEN cancelled = 0 AND diverted = 0 THEN 1 ELSE 0 END)                      AS flown,              -- flights that actually arrived as planned
       SUM(CASE WHEN cancelled = 0 AND diverted = 0 AND arr_delay >= 15 THEN 1 ELSE 0 END)  AS delayed_15,         -- arrived 15+ min late
       SUM(CASE WHEN cancelled = 0 AND diverted = 0 AND arr_delay <  15 THEN 1 ELSE 0 END)  AS ontime              -- arrived less than 15 min late
FROM f
WHERE fl_date IS NOT NULL
GROUP BY ticker, YEAR(fl_date)
"""

# Query 2: pull the yearly financials for each airline.
fin_sql = f"""
SELECT Ticker AS ticker, {FY} AS fiscal_year,
       {REV}   AS revenue_m,            -- revenue (USD millions)
       {NET}   AS net_income_m,         -- net income (USD millions)
       {OPINC} AS op_income_m           -- operating income (USD millions)
FROM {INCOME}
"""

ops = pd.read_sql(flights_sql, engine)  # run query 1 -> table "ops"  (operations)
fin = pd.read_sql(fin_sql, engine)      # run query 2 -> table "fin"  (financials)


# =====================================================================
# 4. BUILD THE ANALYSIS TABLE ("panel": one row per airline per year)
# =====================================================================
# Make sure every column except the airline name is a real number.
# errors="coerce" turns anything unreadable into blank (NaN) instead of crashing.
for d in (ops, fin):
    for c in d.columns.difference(["ticker"]):
        d[c] = pd.to_numeric(d[c], errors="coerce")

# Operations measures, each a rate between 0 and 1:
ops["cancel_rate"] = ops.cancelled_flights / ops.flights   # share of scheduled flights cancelled
ops["delay_rate"]  = ops.delayed_15 / ops.flown            # share of flown flights arriving 15+ min late
ops["ontime_rate"] = ops.ontime / ops.flights              # share arriving on time; cancellations/diversions count as NOT on time

# Profit margins: profit divided by revenue, so big and small airlines are comparable.
fin["net_margin"] = fin.net_income_m / fin.revenue_m       # e.g. -0.20 means a loss of 20% of revenue
fin["op_margin"]  = fin.op_income_m  / fin.revenue_m

# Join the two tables so each row has both an airline-year's operations AND its financials.
# validate="one_to_one" raises an error if any airline-year appears twice (a data problem).
panel = ops.merge(fin, on=["ticker", "fiscal_year"], validate="one_to_one")

# Keep only complete years. A partial year (like 2026, Jan-May) would compare
# 5 months of flights to 12 months of finances and distort the results.
panel = panel[panel.months_present == 12].copy()

# Revenue measures. Raw revenue mostly reflects how BIG an airline is, so we also use:
panel["revenue_per_flight"] = panel.revenue_m * 1e6 / panel.flights                    # dollars of revenue per flight
panel["log_revenue"] = np.log(panel.revenue_m.where(panel.revenue_m > 0))              # log shrinks the size gap between airlines

# Drop any row with a missing value in the columns we test, then renumber the rows.
panel = panel.dropna(subset=["cancel_rate", "delay_rate", "ontime_rate", "net_margin",
                             "op_margin", "revenue_per_flight", "log_revenue"]).reset_index(drop=True)

print(len(panel), "ticker-years\n", panel.groupby("ticker").size().to_string())   # sanity check: rows per airline


# =====================================================================
# 5. CORRELATION TOOLS
# =====================================================================
def demean(d, cols, groups):
    """
    Subtract each group's average from the values in `cols`.
    Example: groups=["ticker"] subtracts each airline's own average, so the
    correlation then asks "when an airline did worse than ITS usual, did its
    profits also fall?" instead of comparing different airlines to each other.
    Also returns how many parameters were absorbed (used later for degrees of freedom).
    """
    d = d.copy()
    if not groups:                                  # no grouping = the plain "pooled" version
        return d, 1                                 # (1 = just the overall average)
    for _ in range(25):                             # repeat so it also works when groups are uneven
        for g in groups:
            d[cols] = d[cols] - d.groupby(g)[cols].transform("mean")
    return d, sum(d[g].nunique() for g in groups) - (len(groups) - 1)


def corr_test(df, x, y, sign, groups):
    """
    Test whether x and y are correlated.
      x, y   : the two columns to compare
      sign   : the direction your hypothesis predicts (-1 = negative, +1 = positive)
      groups : what to remove first (see demean above)
    """
    d = df[[x, y, "ticker", "fiscal_year"]].dropna()     # keep only complete rows
    n = len(d)                                           # number of data points
    d, k = demean(d, [x, y], groups)                     # remove airline and/or year averages if requested
    r = d[x].corr(d[y])                                  # Pearson correlation: -1 to +1, 0 = no relationship
    dof = n - k - 1                                      # degrees of freedom (how much real information we have)

    # Start with an empty result in case the test can't be run (too little data)
    out = dict(n=n, pearson_r=r, ci_low=np.nan, ci_high=np.nan, p_one_sided=np.nan,
               spearman_rho=np.nan, expected_sign=sign)
    if dof < 3 or not np.isfinite(r) or abs(r) >= 1:
        return out

    # p-value: the chance of seeing a correlation this strong if there were really none.
    # "Two-sided" counts a strong relationship in either direction.
    p2 = 2 * stats.t.sf(abs(r * np.sqrt(dof / (1 - r**2))), dof)

    # 95% confidence interval for r (Fisher transform). If the range includes 0,
    # the data can't tell whether the relationship is positive or negative.
    se = 1 / np.sqrt(n - k - 2)
    lo = np.tanh(np.arctanh(r) - 1.96 * se)
    hi = np.tanh(np.arctanh(r) + 1.96 * se)

    out.update(
        ci_low=lo, ci_high=hi,
        # One-sided p-value: only counts evidence in the direction you predicted.
        # If the data point the OTHER way, the p-value is large (close to 1).
        p_one_sided=p2 / 2 if np.sign(r) == sign else 1 - p2 / 2,
        # Spearman rho: the same idea using rankings, so one extreme value can't dominate.
        spearman_rho=stats.spearmanr(d[x], d[y])[0],
    )
    return out


def holm(p):
    """
    Holm correction for running many tests at once.
    The more tests you run, the more likely one looks "significant" by pure luck,
    so this raises the p-values to account for it. Output is in the original order.
    """
    p = np.asarray(pd.Series(p).fillna(1.0), dtype=float)
    adj, run = np.empty(len(p)), 0.0
    for rank, i in enumerate(np.argsort(p)):             # go from smallest p-value to largest
        run = max(run, (len(p) - rank) * p[i])           # multiply by how many tests remain
        adj[i] = min(1.0, run)                           # a p-value can't exceed 1
    return adj


# =====================================================================
# 6. DEFINE AND RUN THE TESTS
# =====================================================================
# Three versions of every test, from least to most careful:
SPECS = {
    "Pooled":                [],                          # all airline-years together
    "Within airline":        ["ticker"],                  # each airline compared to its own average
    "Within airline + year": ["ticker", "fiscal_year"],   # also removes things that hit every airline in a year
}

# What to compare for each hypothesis, and the direction predicted.
HYPS = {
    # H1: more cancellations/delays -> LOWER margins and revenue  (negative correlation)
    "H1": dict(x=["cancel_rate", "delay_rate"],
               y=["net_margin", "op_margin", "revenue_per_flight", "log_revenue"], sign=-1),
    # H2: better on-time performance -> HIGHER margins  (positive correlation)
    "H2": dict(x=["ontime_rate"], y=["net_margin", "op_margin"], sign=+1),
}

# Run every combination of hypothesis x version x (x, y) pair. One result row per test.
rows = [dict(hypothesis=h, spec=s, x=x, y=y, **corr_test(panel, x, y, cfg["sign"], g))
        for h, cfg in HYPS.items() for s, g in SPECS.items() for x in cfg["x"] for y in cfg["y"]]
res = pd.DataFrame(rows)

# Adjust p-values for running many tests (done separately within each hypothesis and version).
res["p_holm"] = res.groupby(["hypothesis", "spec"])["p_one_sided"].transform(
    lambda s: pd.Series(holm(s.values), index=s.index))

# A test counts as "supported" only if BOTH are true:
#   (1) the correlation points the way the hypothesis predicted, AND
#   (2) the adjusted p-value is below ALPHA (0.05).
res["supported"] = (np.sign(res.pearson_r) == res.expected_sign) & (res.p_holm < ALPHA)

# Print the results table.
#   pearson_r    = strength/direction of the relationship (-1 to +1)
#   ci_low/high  = plausible range for the true correlation
#   spearman_rho = rank-based check of the same thing
#   p_one_sided  = p-value for the predicted direction;  p_holm = the same, adjusted for many tests
print(res[["hypothesis", "spec", "x", "y", "n", "pearson_r", "ci_low", "ci_high",
           "spearman_rho", "p_one_sided", "p_holm", "supported"]].round(3).to_string())


# =====================================================================
# 7. CHARTS
# =====================================================================
# Each dot is one airline in one year; the black line is the overall trend and the gray
# band is its uncertainty. A wide band means the trend isn't reliable.
pairs = [("cancel_rate", "net_margin"), ("delay_rate", "net_margin"), ("ontime_rate", "net_margin"),
         ("cancel_rate", "revenue_per_flight"), ("delay_rate", "revenue_per_flight")]

fig, axes = plt.subplots(2, 3, figsize=(16, 9))          # a 2-row x 3-column grid of charts
axes = axes.ravel()                                      # flatten the grid into a simple list
for ax, (x, y) in zip(axes, pairs):
    sns.scatterplot(data=panel, x=x, y=y, hue="ticker", ax=ax)                        # dots, colored by airline
    sns.regplot(data=panel, x=x, y=y, scatter=False, color="black",
                line_kws={"lw": 1}, ax=ax)                                            # trend line + uncertainty band
    ax.set_title(f"{y} vs {x}")
for ax in axes[len(pairs):]:                             # hide the unused sixth chart slot
    ax.axis("off")
plt.tight_layout()
plt.show()


# ==============================================================================
# Method 3 - Interpretation - Correlation Analysis
# ==============================================================================

# ==============================================================================
# Method 4 - Multiple Linear Regression
# ==============================================================================

# ==============================================================================
# SQL-5 — Method 4 data load: 10,000 random flights, all four airlines
# ==============================================================================

# 3.4 - Load flight data for Multiple Linear Regression

# %pip install -q statsmodels

import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt

# Check the existing SQL connection
if "conn" not in globals():
    raise RuntimeError(
        "Run the SQL connection cells at the top first."
    )

query_34 = """
SELECT TOP (10000)
    Airline_ID,
    CAST(Arrival_Delay AS FLOAT) AS Arrival_Delay,
    CAST(Distance AS FLOAT) AS Distance,
    CAST(Taxi_Out AS FLOAT) AS Taxi_Out,
    DATEPART(QUARTER, Flight_Date) AS Flight_Quarter,
    FLOOR(
        TRY_CONVERT(INT, CRS_Departure_Time) / 100.0
    ) AS Departure_Hour
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Airline_ID IN ('AA', 'F9', 'G4', 'NK')
  AND Cancelled = 0
  AND Diverted = 0
  AND Arrival_Delay IS NOT NULL
  AND Distance IS NOT NULL
  AND Taxi_Out IS NOT NULL
  AND TRY_CONVERT(INT, CRS_Departure_Time)
      BETWEEN 0 AND 2359
ORDER BY NEWID();
"""

cursor_34 = conn.cursor()
cursor_34.execute(query_34)
columns_34 = [x[0] for x in cursor_34.description]
rows_34 = cursor_34.fetchall()
cursor_34.close()

df_34 = pd.DataFrame.from_records(
    rows_34,
    columns=columns_34
)

numeric_cols = [
    "Arrival_Delay",
    "Distance",
    "Taxi_Out",
    "Flight_Quarter",
    "Departure_Hour"
]

for col in numeric_cols:
    df_34[col] = pd.to_numeric(
        df_34[col], errors="coerce"
    )

df_34 = df_34.dropna()

df_34 = df_34[
    df_34["Departure_Hour"].between(0, 23)
]

print("Total flights:", len(df_34))
print("Airlines:")
print(df_34["Airline_ID"].value_counts())
display(df_34.head())



# ==============================================================================
# R13 · SQL-54 — Multiple linear regression of Spirit arrival delay
# ==============================================================================
# R13 — Multiple linear regression: what drives Spirit's arrival delays?
# Inputs : SQL-54 — 10,000 completed Spirit (NK) flights, 2021–2025
# Output : OLS with HC3 robust standard errors, coefficient table, VIF check
# %pip install -q statsmodels
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor

query_13 = """
-- SQL-54: reproducible sample of 10,000 completed Spirit flights (same flights every run)
SELECT TOP (10000)
       CAST(Arrival_Delay   AS float) AS Arrival_Delay,
       CAST(Departure_Delay AS float) AS Departure_Delay,
       CAST(Distance        AS float) AS Distance,
       CAST(Taxi_Out        AS float) AS Taxi_Out
FROM dbo.Flights
WHERE Airline_ID = 'NK'
  AND Flight_Date >= '2021-01-01' AND Flight_Date < '2026-01-01'
  AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
  AND Arrival_Delay IS NOT NULL AND Departure_Delay IS NOT NULL
  AND Distance IS NOT NULL AND Taxi_Out IS NOT NULL
ORDER BY CHECKSUM(Flight_Date, Flight_Num, Origin, CRS_Departure_Time),
         Flight_Date, Flight_Num, Origin, Destination, CRS_Departure_Time;
"""
df_13 = pd.read_sql(query_13, conn).apply(pd.to_numeric, errors="coerce").dropna()
print(f"Spirit flights in sample: {len(df_13):,}")

model_13 = smf.ols("Arrival_Delay ~ Departure_Delay + Distance + Taxi_Out", data=df_13).fit(cov_type="HC3")
coef_13 = pd.DataFrame({
    "Coefficient": model_13.params,
    "Robust SE (HC3)": model_13.bse,
    "p-value": model_13.pvalues,
    "95% CI low": model_13.conf_int()[0],
    "95% CI high": model_13.conf_int()[1],
})
display(coef_13.round(4))
print(f"R-squared: {model_13.rsquared:.3f} | Adj. R-squared: {model_13.rsquared_adj:.3f} | n = {int(model_13.nobs):,}")

# Multicollinearity check: VIF above ~5 would signal overlapping predictors
X_vif13 = df_13[["Departure_Delay", "Distance", "Taxi_Out"]].assign(const=1.0)
vif_13 = pd.DataFrame({"Variable": X_vif13.columns[:-1],
                       "VIF": [variance_inflation_factor(X_vif13.values, i) for i in range(X_vif13.shape[1] - 1)]})
display(vif_13.round(2))


# ==============================================================================
# R14 — Regression diagnostics: residual plots, Q-Q plot, Breusch-Pagan test
# ==============================================================================
# R14 — Regression diagnostics for R13
# Inputs : model_13 and df_13 from R13
# Output : residuals vs fitted, residual histogram, Q-Q plot, Breusch-Pagan test
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan

fitted_13, resid_13 = model_13.fittedvalues, model_13.resid
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
axes[0].scatter(fitted_13, resid_13, s=6, alpha=0.3)
axes[0].axhline(0, color="black", lw=1)
axes[0].set(title="Residuals vs. fitted", xlabel="Fitted arrival delay (min)", ylabel="Residual (min)")
axes[1].hist(resid_13.clip(-60, 60), bins=60)
axes[1].set(title="Residual distribution (display clipped to ±60 min)", xlabel="Residual (min)", ylabel="Flights")
sm.qqplot(resid_13, line="s", ax=axes[2], markersize=2, alpha=0.4)
axes[2].set_title("Normal Q-Q plot of residuals")
plt.tight_layout(); plt.show()

bp_stat, bp_p, _, _ = het_breuschpagan(resid_13, model_13.model.exog)
print(f"Breusch-Pagan test: LM = {bp_stat:,.1f}, p = {bp_p:.3g}")
print("p < 0.05 means residual spread changes with the predictors (heteroskedasticity),"
      " which is why R13 reports HC3 robust standard errors.")


# ==============================================================================
# Method 4 - Interpretation - Multiple Linear Regression
# ==============================================================================

# ==============================================================================
# Method 5 - Logistic Regression
# ==============================================================================

# ==============================================================================
# R15 · SQL-6 — Logistic regression: late or cancelled flights
# ==============================================================================
# %pip install -q statsmodels scikit-learn
import re
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, roc_curve, accuracy_score, confusion_matrix

warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy")

# ---------- 0. use the existing connection ----------
if "conn" not in globals():
    raise RuntimeError("Run your SQL connection cell first (the one that defines `conn`).")
pd.read_sql("SELECT 1 AS ok", conn)
print("Connection OK")

# ---------- 1. pull a random sample of flights, joined to the income statement ----------
SAMPLE_DENOM = 25          # keep about 1 in 25 flights (~4%); lower = more data but slower

sql = f"""
WITH s AS (                                         -- sample FIRST, then join (much faster)
    SELECT Ticker, Flight_Date, Cancelled, Arrival_Delay, CRS_Departure_Time, Origin, Distance
    FROM dbo.Flights
    WHERE ISNULL(Diverted, 0) = 0                   -- diverted flights have no Arrival_Delay
      AND (ISNULL(Cancelled, 0) = 1 OR Arrival_Delay IS NOT NULL)
      AND Flight_Date < '2026-01-01'                -- 2026 has no financials yet
      AND CHECKSUM(Flight_Date, Flight_Num, Origin, CRS_Departure_Time, Airline_ID) % {SAMPLE_DENOM} = 0   -- same flights every run
)
SELECT
    CASE WHEN ISNULL(s.Cancelled, 0) = 1 OR s.Arrival_Delay >= 15 THEN 1 ELSE 0 END AS late_or_cancelled,
    s.Ticker                                   AS airline,
    MONTH(s.Flight_Date)                       AS month,
    DATENAME(weekday, s.Flight_Date)           AS day_of_week,
    (s.CRS_Departure_Time / 100) % 24          AS sched_dep_hour,
    s.Origin                                   AS origin,
    CAST(s.Distance AS float)                  AS distance_miles,
    CAST(i.Operating_income_loss / NULLIF(i.Total_operating_revenues, 0) AS float)      AS operating_margin,
    CAST(i.Net_income_loss / NULLIF(i.Total_operating_revenues, 0) AS float)            AS net_margin,
    CAST(i.Salaries_wages_and_benefits / NULLIF(i.Total_operating_expenses, 0) AS float) AS labor_cost_share,
    CAST(i.Aircraft_fuel / NULLIF(i.Total_operating_expenses, 0) AS float)              AS fuel_cost_share,
    CAST(i.Maintenance_materials_and_repairs / NULLIF(i.Total_operating_expenses, 0) AS float) AS maintenance_cost_share
FROM s
JOIN dbo.Income_Statement i
  ON i.Ticker = s.Ticker AND i.Fiscal_Year = YEAR(s.Flight_Date)
"""
df = pd.read_sql(sql, conn)

# make sure numeric columns are real numbers (SQL drivers sometimes return Decimal/object types)
num_cols = ["distance_miles", "operating_margin", "net_margin",
            "labor_cost_share", "fuel_cost_share", "maintenance_cost_share"]
for c in ["late_or_cancelled", "month", "sched_dep_hour"] + num_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")
print(f"{len(df):,} flights pulled | late or cancelled: {df.late_or_cancelled.mean():.1%}")

# ---------- 2. prepare features ----------
d = df.dropna().copy()
d["month"] = d.month.astype(int)
d["dep_period"] = pd.cut(d.sched_dep_hour, bins=[-1, 4, 8, 11, 16, 20, 23],
                         labels=["00-04 overnight", "05-08 early morning", "09-11 late morning",
                                 "12-16 afternoon", "17-20 evening", "21-23 night"]).astype(str)
top_airports = d.origin.value_counts().head(15).index          # 15 busiest origins, rest = OTHER
d["origin_grp"] = np.where(d.origin.isin(top_airports), d.origin, "OTHER")

# ---------- 3. 80/20 train/test split ----------
d = d.sort_values(list(d.columns)).reset_index(drop=True)   # canonical order so the split is reproducible
train, test = train_test_split(d, test_size=0.2, random_state=42, stratify=d.late_or_cancelled)
train, test = train.copy(), test.copy()
for c in num_cols:                                              # standardize using TRAIN statistics
    mu, sd = train[c].mean(), train[c].std()
    train[c + "_z"], test[c + "_z"] = (train[c] - mu) / sd, (test[c] - mu) / sd

formula = ("late_or_cancelled ~ C(airline, Treatment('AAL')) + C(month, Treatment(10))"
           " + C(day_of_week, Treatment('Tuesday')) + C(dep_period, Treatment('05-08 early morning'))"
           " + C(origin_grp, Treatment('OTHER')) + " + " + ".join(c + "_z" for c in num_cols))

# ---------- 4. fit ----------
model = smf.logit(formula, data=train)
try:
    res = model.fit(disp=0, maxiter=200)
except Exception:
    res = model.fit(disp=0, maxiter=500, method="bfgs")

# ---------- 5. performance on the held-out 20% ----------
p = res.predict(test)
y = test.late_or_cancelled
print(f"\nTrain rows: {len(train):,} | Test rows: {len(test):,} | Late/cancelled rate: {y.mean():.1%}")
print(f"ROC AUC: {roc_auc_score(y, p):.3f}   (0.5 = coin flip, 1.0 = perfect)")
print(f"Baseline accuracy (always predict on-time): {1 - y.mean():.1%}")
for thr in (0.5, train.late_or_cancelled.mean()):
    pred = (p >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    print(f"\nThreshold {thr:.2f}: accuracy {accuracy_score(y, pred):.1%} | "
          f"caught {tp / (tp + fn):.1%} of late/cancelled flights | "
          f"false alarms {fp / (fp + tn):.1%} of on-time flights")
    print(pd.DataFrame([[f"{tn:,}", f"{fp:,}"], [f"{fn:,}", f"{tp:,}"]],
                       index=["Actual on-time", "Actual late/cancelled"],
                       columns=["Predicted on-time", "Predicted late/cancelled"]).to_string())

# ---------- 6. odds ratios ----------
def tidy(name):
    m = re.match(r"C\((\w+), Treatment\(.*\)\)\[T\.(.*)\]", name)
    return f"{m.group(1)} = {m.group(2)}" if m else name

ci = res.conf_int()
orr = pd.DataFrame({"odds_ratio": np.exp(res.params), "ci_low": np.exp(ci[0]), "ci_high": np.exp(ci[1]),
                    "p_value": res.pvalues}).drop(index="Intercept")
orr.index = [tidy(i) for i in orr.index]
orr = orr.reindex(np.abs(np.log(orr.odds_ratio)).sort_values(ascending=False).index)
orr["p_value"] = orr.p_value.map(lambda v: "<0.001" if v < 0.001 else f"{v:.3f}")
print("\nTOP 25 FACTORS (odds ratio > 1 = more likely late/cancelled)")
print(orr.head(25).round(3).to_string())

# ---------- 7. ROC curve ----------
fpr, tpr, _ = roc_curve(y, p)
plt.figure(figsize=(5, 5)); plt.plot(fpr, tpr); plt.plot([0, 1], [0, 1], "--", color="gray")
plt.xlabel("False positive rate"); plt.ylabel("True positive rate"); plt.title("ROC curve (test set)")
plt.tight_layout(); plt.show()


# ==============================================================================
# R16 — Gradient boosting vs. logistic regression
# ==============================================================================
# R16 — Gradient boosting vs. logistic regression: can a more flexible model predict late/cancelled flights better?
# Inputs : train, test, num_cols and p (logistic predictions) from Method 5 (R15)
# Output : AUC comparison, ROC curves, grouped permutation importance
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, roc_curve, accuracy_score

cat_cols_16 = ["airline", "month", "day_of_week", "dep_period", "origin_grp"]
z_cols_16 = [c + "_z" for c in num_cols]
both_16 = pd.concat([train, test])
X_16 = pd.concat([pd.get_dummies(both_16[cat_cols_16].astype(str)), both_16[z_cols_16]], axis=1).astype(float)
X_tr16, X_te16 = X_16.iloc[:len(train)], X_16.iloc[len(train):]
y_tr16, y_te16 = train["late_or_cancelled"].values, test["late_or_cancelled"].values

gb_16 = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.08, max_leaf_nodes=31,
                                       early_stopping=True, random_state=42)
gb_16.fit(X_tr16, y_tr16)
p_gb16 = gb_16.predict_proba(X_te16)[:, 1]
p_lr16 = np.asarray(p)  # logistic-regression test predictions from Method 5

auc_lr, auc_gb = roc_auc_score(y_te16, p_lr16), roc_auc_score(y_te16, p_gb16)
thr_16 = y_tr16.mean()  # same "base-rate" threshold used in Method 5
comparison_16 = pd.DataFrame({
    "Model": ["Logistic regression (Method 5)", "Gradient boosting"],
    "ROC AUC": [auc_lr, auc_gb],
    f"Accuracy at threshold {thr_16:.2f}": [accuracy_score(y_te16, p_lr16 >= thr_16),
                                            accuracy_score(y_te16, p_gb16 >= thr_16)],
    "Late/cancelled flights caught": [((p_lr16 >= thr_16) & (y_te16 == 1)).sum() / (y_te16 == 1).sum(),
                                      ((p_gb16 >= thr_16) & (y_te16 == 1)).sum() / (y_te16 == 1).sum()],
})
display(comparison_16.round(3))

fig, ax = plt.subplots(figsize=(5.5, 5.5))
for probs, label in [(p_lr16, f"Logistic (AUC {auc_lr:.3f})"), (p_gb16, f"Gradient boosting (AUC {auc_gb:.3f})")]:
    fpr, tpr, _ = roc_curve(y_te16, probs)
    ax.plot(fpr, tpr, label=label)
ax.plot([0, 1], [0, 1], "--", color="gray")
ax.set(title="ROC curves on the same test set", xlabel="False positive rate", ylabel="True positive rate")
ax.legend(); plt.tight_layout(); plt.show()

# Grouped permutation importance: shuffle all columns of one original variable together, measure the AUC drop
rng_16 = np.random.default_rng(42)
sample_16 = X_te16.sample(n=min(20000, len(X_te16)), random_state=42)
y_s16 = test.loc[sample_16.index, "late_or_cancelled"].values
base_16 = roc_auc_score(y_s16, gb_16.predict_proba(sample_16)[:, 1])
groups_16 = {v: [c for c in X_16.columns if c.startswith(v + "_")] for v in cat_cols_16}
groups_16.update({c.replace("_z", ""): [c] for c in z_cols_16})
imp_16 = []
for name, cols in groups_16.items():
    shuffled = sample_16.copy()
    shuffled[cols] = shuffled[cols].values[rng_16.permutation(len(shuffled))]
    imp_16.append({"Variable": name, "AUC drop when shuffled": base_16 - roc_auc_score(y_s16, gb_16.predict_proba(shuffled)[:, 1])})
imp_16 = pd.DataFrame(imp_16).sort_values("AUC drop when shuffled", ascending=False)
display(imp_16.round(4))


# ==============================================================================
# Method 5 - Interpretation - Logistic Regression
# ==============================================================================

# ==============================================================================
# Method 6: Time-Series Analysis
# ==============================================================================

# ==============================================================================
# SQL-7 — Spirit monthly cancellation rate, 2021–2025
# ==============================================================================
# SQL Code executed from Python cell using pd.read_sql
import pandas as pd

query = """
SELECT
    YEAR(Flight_Date) AS Flight_Year,
    MONTH(Flight_Date) AS Flight_Month,
    COUNT(*) AS Total_Flights,
    SUM(CASE WHEN Cancelled = 1 THEN 1 ELSE 0 END)
        AS Cancelled_Flights,
    ROUND(
        100.0 * SUM(
            CASE WHEN Cancelled = 1 THEN 1 ELSE 0 END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS Cancellation_Rate
FROM dbo.Flights
WHERE Ticker = 'SAVE'
  AND Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
GROUP BY
    YEAR(Flight_Date),
    MONTH(Flight_Date)
ORDER BY
    Flight_Year,
    Flight_Month;
"""

# Run the query and display the results
time_series_df = pd.read_sql(query, conn)
display(time_series_df)


# ==============================================================================
# R17 — Charts: Spirit monthly flights and cancellation rate
# ==============================================================================
# R17 — Spirit monthly cancellations as a time series (Python version of the Excel chart above)
# Inputs : time_series_df from SQL-7 (cell above)
# Output : flight volume and cancellation rate over time with a 3-month moving average
import matplotlib.pyplot as plt
ts_17 = time_series_df.copy()
for c in ["Total_Flights", "Cancelled_Flights", "Cancellation_Rate"]:
    ts_17[c] = pd.to_numeric(ts_17[c], errors="coerce")
ts_17["Month"] = pd.to_datetime(dict(year=ts_17.Flight_Year, month=ts_17.Flight_Month, day=1))
ts_17 = ts_17.set_index("Month").sort_index()
ts_17["Rate_3M_Avg"] = ts_17["Cancellation_Rate"].rolling(3).mean()

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
ax1.bar(ts_17.index, ts_17["Total_Flights"], width=20)
ax1.set(title="Spirit Airlines: scheduled flights per month", ylabel="Flights")
ax2.plot(ts_17.index, ts_17["Cancellation_Rate"], marker="o", ms=3, label="Monthly cancellation rate")
ax2.plot(ts_17.index, ts_17["Rate_3M_Avg"], lw=2.5, label="3-month moving average")
for month, row in ts_17.nlargest(2, "Cancellation_Rate").iterrows():
    ax2.annotate(f"{month:%b %Y}: {row.Cancellation_Rate:.2f}%", (month, row.Cancellation_Rate),
                 xytext=(10, -4), textcoords="offset points")
ax2.set(title="Spirit Airlines: monthly cancellation rate", ylabel="Cancelled (%)", xlabel="Month")
ax2.legend(); ax2.grid(alpha=0.25)
plt.tight_layout(); plt.show()

yearly_17 = ts_17.groupby(ts_17.index.year).agg(Flights=("Total_Flights", "sum"), Cancelled=("Cancelled_Flights", "sum"))
yearly_17["Cancellation_Rate_%"] = 100 * yearly_17.Cancelled / yearly_17.Flights
display(yearly_17.round(2))


# ==============================================================================
# R18 — Seasonal decomposition and linear trend test
# ==============================================================================
# R18 — Trend and seasonality: seasonal decomposition + linear trend test
# Inputs : ts_17 from R17
# Output : trend / seasonal / residual components, average seasonal effect by month, trend slope and p-value
from statsmodels.tsa.seasonal import seasonal_decompose
import statsmodels.formula.api as smf

series_18 = ts_17["Cancellation_Rate"].asfreq("MS")
decomp_18 = seasonal_decompose(series_18, model="additive", period=12)
fig = decomp_18.plot()
fig.set_size_inches(11, 8)
fig.suptitle("Spirit monthly cancellation rate: seasonal decomposition (additive, 12-month season)", y=1.01)
plt.tight_layout(); plt.show()

season_18 = (decomp_18.seasonal.groupby(decomp_18.seasonal.index.month).mean()
             .rename("Seasonal effect (percentage points)").to_frame())
season_18.index.name = "Month"
display(season_18.round(2))

trend_df_18 = pd.DataFrame({"rate": series_18.values, "t": range(len(series_18))})
trend_18 = smf.ols("rate ~ t", data=trend_df_18).fit(cov_type="HC3")
print(f"Linear trend: {trend_18.params['t']:+.3f} percentage points per month "
      f"(p = {trend_18.pvalues['t']:.3f}); over {len(series_18) - 1} months = {(len(series_18) - 1) * trend_18.params['t']:+.2f} points")


# ==============================================================================
# Method 6 - Interpretation - Time-Series Analysis
# ==============================================================================

# ==============================================================================
# Method 7 - Clustering (K-means)
# ==============================================================================

# ==============================================================================
# R19 · SQL-8 — K-means clustering of airports
# ==============================================================================
#3.7
# %pip install -q scikit-learn

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# Summarize airport performance using flights from 2021–2025
airport_sql = """
SELECT
    Origin AS Airport,
    COUNT(*) AS Flights,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
        THEN CAST(Arrival_Delay AS FLOAT)
    END) AS Avg_Arrival_Delay,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
        THEN CAST(Departure_Delay AS FLOAT)
    END) AS Avg_Departure_Delay,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
        THEN CAST(Taxi_Out AS FLOAT)
    END) AS Avg_Taxi_Out,
    AVG(CAST(Cancelled AS FLOAT)) AS Cancellation_Rate,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
         AND Arrival_Delay IS NOT NULL
        THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END
    END) AS Delay_Rate
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Origin IS NOT NULL
GROUP BY Origin
HAVING COUNT(*) >= 5000
"""

airport_df = pd.read_sql(airport_sql, conn)

features = [
    "Avg_Arrival_Delay",
    "Avg_Departure_Delay",
    "Avg_Taxi_Out",
    "Cancellation_Rate",
    "Delay_Rate"
]

# Keep airports with complete measurements
airport_df = airport_df.dropna(subset=features).copy()
airport_df = airport_df.sort_values("Airport").reset_index(drop=True)

# Standardize features so minutes do not dominate the rates
scaler = StandardScaler()
X = scaler.fit_transform(airport_df[features])

# Compare possible cluster counts
scores = []
inertias = []

for k in range(2, min(7, len(airport_df))):
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(X)

    scores.append({
        "k": k,
        "Silhouette_Score": silhouette_score(X, labels),
        "Inertia": model.inertia_
    })

scores_df = pd.DataFrame(scores)
print(scores_df.round(3).to_string(index=False))

# Choose the k with the highest silhouette score
best_k = int(
    scores_df.loc[scores_df["Silhouette_Score"].idxmax(), "k"]
)

print(f"\nSelected number of clusters: {best_k}")

# Fit the final model
kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
airport_df["Cluster"] = kmeans.fit_predict(X)

# Describe each cluster using the original units
cluster_summary = airport_df.groupby("Cluster").agg(
    Airports=("Airport", "count"),
    Flights=("Flights", "sum"),
    Avg_Arrival_Delay=("Avg_Arrival_Delay", "mean"),
    Avg_Departure_Delay=("Avg_Departure_Delay", "mean"),
    Avg_Taxi_Out=("Avg_Taxi_Out", "mean"),
    Cancellation_Rate=("Cancellation_Rate", "mean"),
    Delay_Rate=("Delay_Rate", "mean")
).round(3)

print("\nCluster profiles:")
print(cluster_summary.to_string())

print("\nAirports in each cluster:")
for cluster in sorted(airport_df["Cluster"].unique()):
    airports = airport_df.loc[
        airport_df["Cluster"] == cluster, "Airport"
    ].tolist()
    print(f"Cluster {cluster}: {', '.join(airports)}")


# ==============================================================================
# Method 7 - Interpretation - Clustering
# ==============================================================================

# ==============================================================================
# Method 8 - ANOVA or T-Test
# ==============================================================================

# ==============================================================================
# R20 · SQL-9 — One-way ANOVA and Tukey HSD
# ==============================================================================
# 3.8 One-way ANOVA and Tukey's HSD test
# %pip install -q scipy statsmodels

import pandas as pd
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd

arrival_sql = """
SELECT
    Airline_ID,
    CAST(Arrival_Delay AS FLOAT) AS Arrival_Delay
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Cancelled = 0
  AND Diverted = 0
  AND Arrival_Delay IS NOT NULL
  AND Airline_ID IN ('AA', 'F9', 'G4', 'NK')
"""

delay_df = pd.read_sql(arrival_sql, conn)
delay_df = delay_df.dropna(subset=["Airline_ID", "Arrival_Delay"])
delay_df = delay_df.sort_values(["Airline_ID", "Arrival_Delay"]).reset_index(drop=True)

# Show the number of flights and average delay for each airline
print("Descriptive statistics by airline:")
print(
    delay_df.groupby("Airline_ID")["Arrival_Delay"]
    .agg(["count", "mean", "std"])
    .round(3)
    .to_string()
)

# Use a reproducible, balanced sample to make Tukey's test manageable
sample_size = min(
    10000,
    int(delay_df.groupby("Airline_ID").size().min())
)

test_df = (
    delay_df.groupby("Airline_ID", group_keys=False)
    .sample(n=sample_size, random_state=42)
    .reset_index(drop=True)
)

groups = [
    test_df.loc[test_df["Airline_ID"] == airline, "Arrival_Delay"]
    for airline in ["AA", "F9", "G4", "NK"]
]

# One-way ANOVA on the same sample used for Tukey's test
f_stat, p_value = stats.f_oneway(*groups)

print(f"\nANOVA F-statistic: {f_stat:.4f}")
print(f"ANOVA p-value: {p_value:.6g}")
print(f"Significant at alpha = 0.05: {p_value < 0.05}")

# Tukey's post-hoc comparison
tukey = pairwise_tukeyhsd(
    endog=test_df["Arrival_Delay"],
    groups=test_df["Airline_ID"],
    alpha=0.05
)

print("\nTukey HSD results:")
print(tukey)


# ==============================================================================
# R21 — Kruskal-Wallis and Mann-Whitney U (non-parametric check)
# ==============================================================================
# R21 — Non-parametric check of Method 8: Kruskal-Wallis + pairwise Mann-Whitney U (Spirit vs. each competitor)
# Why    : arrival delays are heavily right-skewed, so ANOVA's normality assumption is doubtful.
# Inputs : delay_df from Method 8 (R20)
# Output : medians, Kruskal-Wallis H, pairwise Mann-Whitney with Holm correction and effect sizes
from scipy import stats
from statsmodels.stats.multitest import multipletests

summary_21 = delay_df.groupby("Airline_ID")["Arrival_Delay"].agg(
    Flights="count", Mean="mean", Median="median",
    P75=lambda s: s.quantile(0.75), P90=lambda s: s.quantile(0.90))
display(summary_21.round(2))

# Same-size random sample per airline keeps the tests fast and comparable
sample_21 = (delay_df.groupby("Airline_ID", group_keys=False)
             .sample(n=min(50000, int(delay_df.groupby("Airline_ID").size().min())), random_state=42))
groups_21 = {a: g["Arrival_Delay"].values for a, g in sample_21.groupby("Airline_ID")}
H_21, p_kw21 = stats.kruskal(*groups_21.values())
print(f"Kruskal-Wallis H = {H_21:,.1f}, p = {p_kw21:.3g}  (n = {len(sample_21):,})")

rows_21 = []
for other in [a for a in groups_21 if a != "NK"]:
    U, p_val = stats.mannwhitneyu(groups_21["NK"], groups_21[other], alternative="two-sided")
    n1, n2 = len(groups_21["NK"]), len(groups_21[other])
    rows_21.append({"Comparison": f"NK vs {other}", "U": U, "p (raw)": p_val,
                    "P(Spirit delay > other)": U / (n1 * n2),          # common-language effect size
                    "Rank-biserial r": 2 * U / (n1 * n2) - 1})
mw_21 = pd.DataFrame(rows_21)
mw_21["p (Holm)"] = multipletests(mw_21["p (raw)"], method="holm")[1]
mw_21["Significant at 0.05"] = mw_21["p (Holm)"] < 0.05
display(mw_21.round(4))


# ==============================================================================
# R22 · SQL-55 — Chi-square: cancellation reason × airline
# ==============================================================================
# R22 — Chi-square test: does the REASON for cancellations differ by airline?
# Inputs : SQL-55 (cancelled flights by airline, year and reason)
# Output : contingency table, chi-square test, Cramér's V, standardized-residual heatmap, Spirit's reasons by year
from scipy.stats import chi2_contingency
import seaborn as sns

sql_55 = """
-- SQL-55
SELECT f.Ticker,
       YEAR(f.Flight_Date) AS Year,
       ISNULL(k.Description, f.Cancellation_Code) AS Reason,
       COUNT(*) AS Cancelled_Flights
FROM dbo.Flights f
LEFT JOIN dbo.Cancellation_Key k ON k.Code = f.Cancellation_Code
WHERE ISNULL(f.Cancelled,0) = 1
  AND NULLIF(LTRIM(RTRIM(f.Cancellation_Code)),'') IS NOT NULL
GROUP BY f.Ticker, YEAR(f.Flight_Date), ISNULL(k.Description, f.Cancellation_Code);
"""
cx_22 = pd.read_sql(sql_55, conn)
table_22 = cx_22.pivot_table(index="Ticker", columns="Reason", values="Cancelled_Flights",
                             aggfunc="sum", fill_value=0).astype(float)
display(table_22.astype(int))
display((table_22.div(table_22.sum(axis=1), axis=0) * 100).round(1).add_suffix(" (%)"))

chi2_22, p_22, dof_22, expected_22 = chi2_contingency(table_22)
cramers_v_22 = np.sqrt(chi2_22 / (table_22.values.sum() * (min(table_22.shape) - 1)))
print(f"Chi-square = {chi2_22:,.1f}, df = {dof_22}, p = {p_22:.3g}, Cramér's V = {cramers_v_22:.3f}")
print("Cramér's V: ~0.1 small, ~0.3 medium, ~0.5 large association")

std_resid_22 = (table_22 - expected_22) / np.sqrt(expected_22)
plt.figure(figsize=(8, 3.8))
sns.heatmap(std_resid_22, annot=True, fmt=".0f", cmap="RdBu_r", center=0)
plt.title("Standardized residuals: more (red) or fewer (blue) cancellations than expected")
plt.tight_layout(); plt.show()

spirit_22 = cx_22[cx_22.Ticker == "SAVE"].pivot_table(index="Year", columns="Reason", values="Cancelled_Flights",
                                                      aggfunc="sum", fill_value=0)
print("Spirit: share of cancellations by reason and year (%)")
display((spirit_22.div(spirit_22.sum(axis=1), axis=0) * 100).round(1))


# ==============================================================================
# Method 8 - Interpretation - ANOVA, Non-parametric Check and Chi-square
# ==============================================================================

# ==============================================================================
# Method 9 - Principal Component Analysis
# ==============================================================================

# ==============================================================================
# R23 · SQL-10 — Principal component analysis of delay variables
# ==============================================================================

# Section 3.9 — Principal Component Analysis (PCA)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# Load flight delay variables from SQL Server
pca_sql = """
SELECT
    Arrival_Delay,
    Departure_Delay,
    Taxi_Out
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Arrival_Delay IS NOT NULL
  AND Departure_Delay IS NOT NULL
  AND Taxi_Out IS NOT NULL
  AND CHECKSUM(Flight_Date, Flight_Num, Origin, CRS_Departure_Time, Airline_ID) % 70 = 0
"""

pca_df = pd.read_sql(pca_sql, conn).dropna()

print("Flights analyzed:", len(pca_df))
print("\nVariables used:")
print(list(pca_df.columns))

# Standardize variables so each contributes on a comparable scale
scaler = StandardScaler()
X_scaled = scaler.fit_transform(pca_df)

# Fit PCA
pca = PCA()
pca.fit(X_scaled)

# Table of explained variance
variance_table = pd.DataFrame({
    "Principal Component": [
        f"PC{i+1}" for i in range(len(pca.explained_variance_ratio_))
    ],
    "Variance Explained (%)": pca.explained_variance_ratio_ * 100,
    "Cumulative Variance (%)": (
        np.cumsum(pca.explained_variance_ratio_) * 100
    )
})

print("\nVariance Explained:")
display(variance_table.round(3))

# Component loadings
loadings = pd.DataFrame(
    pca.components_.T,
    index=pca_df.columns,
    columns=[f"PC{i+1}" for i in range(len(pca_df.columns))]
)

print("\nPCA Component Loadings:")
display(loadings.round(4))

# Scree plot
plt.figure(figsize=(7, 4))
plt.plot(
    range(1, len(pca.explained_variance_ratio_) + 1),
    pca.explained_variance_ratio_ * 100,
    marker="o"
)
plt.xlabel("Principal Component")
plt.ylabel("Variance Explained (%)")
plt.title("PCA Scree Plot — Flight Delays")
plt.xticks(range(1, len(pca.explained_variance_ratio_) + 1))
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()


# ==============================================================================
# Method 9 - Interpretation - Principal Component Analysis
# ==============================================================================

# ==============================================================================
# Method 10: SQL Aggregation and Querying
# ==============================================================================
import warnings
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy")

engine = conn   # your existing connection

# "Flown" = not cancelled and not diverted
FLOWN = "ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0"

# ---------- display formatting helpers (only change how numbers PRINT) ----------
def money(x): return "" if pd.isna(x) else (f"-${abs(x):,.2f}M" if x < 0 else f"${x:,.2f}M")  # USD millions
def pct(x):   return "" if pd.isna(x) else f"{x:.2%}"      # 0.0123 -> 1.23%
def num(x):   return "" if pd.isna(x) else f"{x:,.0f}"     # 1234567 -> 1,234,567
def mins(x):  return "" if pd.isna(x) else f"{x:,.1f}"     # minutes, 1 decimal

def show(df, formats, index=False):
    """Print a copy of df with the given {column: formatter} applied."""
    out = df.copy()
    for col, f in formats.items():
        if col in out.columns:
            out[col] = out[col].map(f)
    print(out.to_string(index=index))


# ==============================================================================
# SQL-11 — Operations joined to financials per airline-year
# ==============================================================================
q1 = f"""
WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS fiscal_year,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months_present,
           SUM(CASE WHEN ISNULL(Cancelled,0)=1 THEN 1 ELSE 0 END) AS cancelled_flights,
           SUM(CASE WHEN {FLOWN} THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN {FLOWN} AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed_15,
           AVG(CASE WHEN {FLOWN} THEN 1.0*Arrival_Delay END) AS avg_arr_delay
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
)
SELECT a.Airline_Name,
       o.Ticker,
       o.fiscal_year,
       o.flights,
       1.0*o.cancelled_flights / o.flights AS cancel_rate,
       1.0*o.delayed_15 / NULLIF(o.flown,0) AS delay_rate,
       o.avg_arr_delay,
       i.Total_operating_revenues AS revenue_m,
       i.Net_income_loss AS net_income_m,
       i.Net_income_loss / NULLIF(i.Total_operating_revenues,0) AS net_margin
FROM ops o
JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.Fiscal_Year = o.fiscal_year
JOIN dbo.Airlines a ON a.Ticker = o.Ticker
WHERE o.months_present = 12
ORDER BY o.Ticker, o.fiscal_year
"""

by_airline = pd.read_sql(q1, engine)

show(by_airline, {
    "flights": num,
    "cancel_rate": pct, "delay_rate": pct, "net_margin": pct,
    "avg_arr_delay": mins,
    "revenue_m": money, "net_income_m": money,
})


# ==============================================================================
# R24 · SQL-12 — Seasonality by calendar month, with charts
# ==============================================================================
q2 = f"""
WITH m AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           MONTH(Flight_Date) AS mo,
           COUNT(*) AS flights,
           SUM(CASE WHEN ISNULL(Cancelled,0)=1 THEN 1 ELSE 0 END) AS cancelled_flights,
           SUM(CASE WHEN {FLOWN} THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN {FLOWN} AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed_15
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date), MONTH(Flight_Date)
)
SELECT m.Ticker, m.yr, m.mo, m.flights,
       1.0*m.cancelled_flights / m.flights AS cancel_rate,
       1.0*m.delayed_15 / NULLIF(m.flown,0) AS delay_rate,
       i.Net_income_loss / NULLIF(i.Total_operating_revenues,0) AS annual_net_margin
FROM m
LEFT JOIN dbo.Income_Statement i ON i.Ticker = m.Ticker AND i.Fiscal_Year = m.yr
ORDER BY m.Ticker, m.yr, m.mo
"""

by_month = pd.read_sql(q2, engine)

# Average for each calendar month across all years
season = by_month.groupby(["Ticker", "mo"])[["cancel_rate", "delay_rate"]].mean().unstack("Ticker")
print(season.apply(lambda c: c.map(pct)).to_string())    # show rates as percentages

fig, axes = plt.subplots(1, 2, figsize=(14, 4.5))
for ax, col, title in zip(axes, ["cancel_rate", "delay_rate"],
                          ["Cancellation rate", "Delay rate (15+ min)"]):
    season[col].plot(ax=ax, marker="o")
    ax.set_title(f"{title} by calendar month")
    ax.set_xlabel("Month")
    ax.set_xticks(range(1, 13))
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=1))   # axis labels as %
plt.tight_layout()
plt.show()


# ==============================================================================
# R25 · SQL-13 — Busiest and worst airports per airline
# ==============================================================================
q3 = f"""
SELECT Ticker,
       Origin AS airport,
       COUNT(*) AS flights,
       1.0*SUM(CASE WHEN ISNULL(Cancelled,0)=1 THEN 1 ELSE 0 END) / COUNT(*) AS cancel_rate,
       1.0*SUM(CASE WHEN {FLOWN} AND Arrival_Delay >= 15 THEN 1 ELSE 0 END)
           / NULLIF(SUM(CASE WHEN {FLOWN} THEN 1 ELSE 0 END),0) AS delay_rate,
       AVG(1.0*Departure_Delay) AS avg_dep_delay,
       AVG(1.0*Taxi_Out) AS avg_taxi_out
FROM dbo.Flights
GROUP BY Ticker, Origin
"""

by_airport = pd.read_sql(q3, engine)

airport_fmt = {"flights": num, "cancel_rate": pct, "delay_rate": pct,
               "avg_dep_delay": mins, "avg_taxi_out": mins}

print("10 BUSIEST AIRPORTS PER AIRLINE")
top = (by_airport.sort_values(["Ticker", "flights"], ascending=[True, False])
                 .groupby("Ticker").head(10))
show(top, airport_fmt)

print("\n5 WORST AIRPORTS BY DELAY RATE PER AIRLINE (5,000+ flights only)")
big = by_airport[by_airport.flights >= 5000]
worst = (big.sort_values(["Ticker", "delay_rate"], ascending=[True, False])
            .groupby("Ticker").head(5))
show(worst, airport_fmt)


# ==============================================================================
# Method 10 - Interpretation - SQL Aggregation
# ==============================================================================

# ==============================================================================
# Additional Python Analyses
# ==============================================================================

# ==============================================================================
# R26 — Regression with airline and year fixed effects (H1/H2 retest)
# ==============================================================================
# R26 — Fixed-effects regression: within the same airline and controlling for year, do worse operations go with lower margins?
# Inputs : panel from Method 3 (20 airline-years, 2021–2025)
# Output : coefficients for delay and cancellation rates with airline + year fixed effects; robustness without Spirit 2025
import statsmodels.formula.api as smf

fe_rows = []
specs_26 = {
    "Net margin, all 20 airline-years": ("net_margin", panel),
    "Operating margin, all 20 airline-years": ("op_margin", panel),
    "Net margin, excluding Spirit 2025": ("net_margin",
                                          panel[~((panel.ticker == "SAVE") & (panel.fiscal_year == 2025))]),
}
for label, (outcome, data) in specs_26.items():
    m = smf.ols(f"{outcome} ~ delay_rate + cancel_rate + C(ticker) + C(fiscal_year)", data=data).fit()
    for var in ["delay_rate", "cancel_rate"]:
        lo, hi = m.conf_int().loc[var]
        fe_rows.append({"Model": label, "Variable": var, "n": int(m.nobs),
                        "Margin change per +1 pt of rate (pts)": m.params[var], "p-value": m.pvalues[var],
                        "95% CI low": lo, "95% CI high": hi, "R-squared": m.rsquared})
fe_26 = pd.DataFrame(fe_rows)
display(fe_26.round(4))
print("Airline fixed effects compare each airline with its own average; year fixed effects remove shocks that hit all four"
      " airlines in the same year (e.g. the 2021 pandemic recovery). With 20 observations and 10 parameters, treat the"
      " estimates as exploratory.")


# ==============================================================================
# R26 - Interpretation
# ==============================================================================

# ==============================================================================
# R27 · SQL-56 — Spirit before vs. after the bankruptcy filing, compared with Frontier
# ==============================================================================
# R27 — Did Spirit's operations change after its November 2024 bankruptcy filing? (before/after + difference-in-differences)
# Inputs : SQL-56 — daily delay and cancellation rates for Spirit (SAVE) and Frontier (ULCC, comparison airline)
# Output : before/after t-tests per airline, difference-in-differences estimate, daily trend chart
import statsmodels.formula.api as smf
from scipy import stats

BANKRUPTCY_DATE = pd.Timestamp("2024-11-18")   # Spirit's Chapter 11 filing date — confirm against your sources
WINDOW_DAYS = 270                              # ~9 months each side; keeps the "after" window before Spirit's second filing in 2025
start_27 = (BANKRUPTCY_DATE - pd.Timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%d")
end_27 = (BANKRUPTCY_DATE + pd.Timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%d")

sql_56 = """
-- SQL-56
SELECT Ticker, Flight_Date,
       COUNT(*) AS Flights,
       AVG(CAST(ISNULL(Cancelled,0) AS float)) AS Cancel_Rate,
       AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
FROM dbo.Flights
WHERE Ticker IN ('SAVE','ULCC') AND Flight_Date >= ? AND Flight_Date < ?
GROUP BY Ticker, Flight_Date;
"""
daily_27 = pd.read_sql(sql_56, conn, params=[start_27, end_27])
daily_27["Flight_Date"] = pd.to_datetime(daily_27["Flight_Date"])
for c in ["Flights", "Cancel_Rate", "Delay_Rate"]:
    daily_27[c] = pd.to_numeric(daily_27[c], errors="coerce")
daily_27["post"] = (daily_27["Flight_Date"] >= BANKRUPTCY_DATE).astype(int)
daily_27["spirit"] = (daily_27["Ticker"] == "SAVE").astype(int)

rows_27 = []
for ticker, g in daily_27.groupby("Ticker"):
    for metric in ["Delay_Rate", "Cancel_Rate"]:
        before, after = g.loc[g.post == 0, metric].dropna(), g.loc[g.post == 1, metric].dropna()
        t, p_val = stats.ttest_ind(after, before, equal_var=False)
        rows_27.append({"Airline": ticker, "Metric": metric, "Before (mean daily)": before.mean(),
                        "After (mean daily)": after.mean(), "Change": after.mean() - before.mean(),
                        "Welch t": t, "p-value": p_val, "Days before": len(before), "Days after": len(after)})
display(pd.DataFrame(rows_27).round(4))

for metric in ["Delay_Rate", "Cancel_Rate"]:
    did = smf.ols(f"{metric} ~ spirit * post", data=daily_27).fit(cov_type="HC3")
    lo, hi = did.conf_int().loc["spirit:post"]
    print(f"Difference-in-differences ({metric}): Spirit's change minus Frontier's change = "
          f"{did.params['spirit:post'] * 100:+.2f} percentage points (95% CI {lo * 100:+.2f} to {hi * 100:+.2f}), "
          f"p = {did.pvalues['spirit:post']:.3f}")

fig, ax = plt.subplots(figsize=(11, 4.5))
for ticker, g in daily_27.sort_values("Flight_Date").groupby("Ticker"):
    ax.plot(g["Flight_Date"], g["Delay_Rate"].rolling(14, min_periods=7).mean() * 100, label=f"{ticker} (14-day average)")
ax.axvline(BANKRUPTCY_DATE, color="black", ls="--", lw=1)
ax.text(BANKRUPTCY_DATE, ax.get_ylim()[1] * 0.95, " Chapter 11 filing", va="top")
ax.set(title="Share of flights arriving 15+ minutes late: Spirit vs. Frontier around the bankruptcy filing",
       ylabel="Delayed (%)", xlabel="Date")
ax.legend(); ax.grid(alpha=0.25)
plt.tight_layout(); plt.show()


# ==============================================================================
# R27 - Interpretation
# ==============================================================================

# ==============================================================================
# R28 · SQL-57 — Delay propagation along each aircraft's day
# ==============================================================================
# R28 — Delay propagation: does a late aircraft make its next flight late? (Spirit, 2024)
# Inputs : SQL-57 — every completed 2024 Spirit flight with its tail number
# Output : late-rate given previous leg late vs on time, late rate by leg of the day, minutes carried forward
import statsmodels.formula.api as smf

sql_57 = """
-- SQL-57
SELECT Tail_Num, Flight_Date, TRY_CONVERT(int, CRS_Departure_Time) AS Sched_Dep,
       CAST(Departure_Delay AS float) AS Departure_Delay,
       CAST(Arrival_Delay   AS float) AS Arrival_Delay
FROM dbo.Flights
WHERE Ticker = 'SAVE' AND Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
  AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
  AND Arrival_Delay IS NOT NULL AND Departure_Delay IS NOT NULL
  AND NULLIF(LTRIM(RTRIM(Tail_Num)),'') IS NOT NULL;
"""
legs_28 = pd.read_sql(sql_57, conn).sort_values(["Tail_Num", "Flight_Date", "Sched_Dep"]).reset_index(drop=True)
by_day_28 = legs_28.groupby(["Tail_Num", "Flight_Date"])
legs_28["Leg_of_Day"] = by_day_28.cumcount() + 1
legs_28["Prev_Arrival_Delay"] = by_day_28["Arrival_Delay"].shift(1)
legs_28["Late"] = (legs_28["Arrival_Delay"] >= 15).astype(int)
legs_28["Prev_Late"] = (legs_28["Prev_Arrival_Delay"] >= 15).astype(int)
later_28 = legs_28.dropna(subset=["Prev_Arrival_Delay"])
print(f"Flights analysed: {len(legs_28):,} | flights with an earlier leg the same day: {len(later_28):,}")

cond_28 = later_28.groupby("Prev_Late")["Late"].agg(Flights="count", Share_Late="mean")
cond_28.index = ["Previous leg on time", "Previous leg late (15+ min)"]
display(cond_28.round(3))
print(f"Relative risk: a flight is {cond_28.Share_Late.iloc[1] / cond_28.Share_Late.iloc[0]:.1f}x as likely to be late "
      "when the same aircraft's previous flight was late.")

carry_28 = smf.ols("Departure_Delay ~ Prev_Arrival_Delay", data=later_28).fit(cov_type="HC3")
print(f"Each minute of previous-leg arrival delay adds {carry_28.params['Prev_Arrival_Delay']:.2f} minutes "
      f"to the next departure (R² = {carry_28.rsquared:.3f}).")

by_leg_28 = legs_28.assign(Leg=legs_28["Leg_of_Day"].clip(upper=6)).groupby("Leg")["Late"].agg(["count", "mean"])
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar([str(i) if i < 6 else "6+" for i in by_leg_28.index], by_leg_28["mean"] * 100)
ax.set(title="Spirit 2024: share of flights arriving late, by the aircraft's leg of the day",
       xlabel="Leg of the day (1 = first flight)", ylabel="Arrived 15+ min late (%)")
plt.tight_layout(); plt.show()


# ==============================================================================
# R28 - Interpretation
# ==============================================================================

# ==============================================================================
# SQL Query Library (SQL-14 to SQL-53)
# ==============================================================================

# ==============================================================================
# Setup for SQL-14 to SQL-53 (column lookup)
# ==============================================================================
# SQL Query Library — setup (uses the `conn` already opened at the top of this notebook)
import re, warnings
import pandas as pd
from IPython.display import display, Markdown

warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy")
if "conn" not in globals():
    raise RuntimeError("Run the SQL Server connection cells at the top of the notebook first.")

# Look up the long financial column names (e.g. "Long-term debt, less current maturities ...") so the queries
# below don't depend on exact spelling. Check the table this prints: every row should name a real column.
_cols = pd.read_sql(
    "SELECT TABLE_NAME, COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
    "WHERE TABLE_SCHEMA = 'dbo' AND TABLE_NAME IN ('Income_Statement','Balance_Sheet','Cash_Flow')", conn)
_norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

def find_col(table, *fragments):
    """Shortest column in `table` whose name contains every fragment (letters/digits only)."""
    names = _cols.loc[_cols.TABLE_NAME == table, "COLUMN_NAME"]
    hits = [n for n in names if all(f in _norm(n) for f in fragments)]
    return min(hits, key=len) if hits else None

# The fiscal-year column (e.g. Fiscal_Year) and the line items used below
FYRAW = "[" + find_col("Income_Statement", "fiscal") + "]"
LOOKUP = {
    "REV": ("Income_Statement", "totaloperatingrevenue"),
    "NI": ("Income_Statement", "netincome"),
    "OPINC": ("Income_Statement", "operatingincome"),
    "OPEX": ("Income_Statement", "totaloperatingexpense"),
    "FUEL": ("Income_Statement", "aircraftfuel"),
    "LABOR": ("Income_Statement", "salaries"),
    "MAINT": ("Income_Statement", "maintenance"),
    "ARENT": ("Income_Statement", "aircraftrent"),
    "LANDING": ("Income_Statement", "landingfees"),
    "DEPR": ("Income_Statement", "depreciation"),
    "PAXREV": ("Income_Statement", "passengerrevenue"),
    "OTHREV": ("Income_Statement", "nonticket"),
    "INTEXP": ("Income_Statement", "interestexpense"),
    "IMPAIR": ("Income_Statement", "impairment"),
    "RESTRUCT": ("Income_Statement", "restructuring"),
    "REORG": ("Income_Statement", "reorganization"),
    "SPECIAL": ("Income_Statement", "specialcharges"),
    "TA": ("Balance_Sheet", "totalassets"),
    "TCA": ("Balance_Sheet", "totalcurrentassets"),
    "TCL": ("Balance_Sheet", "totalcurrentliabilities"),
    "CASH": ("Balance_Sheet", "cashandcashequivalents"),
    "STI": ("Balance_Sheet", "shortterminvestment"),
    "LTD": ("Balance_Sheet", "longtermdebtless"),
    "CURMAT": ("Balance_Sheet", "currentmaturities"),
    "OPLEASE_NC": ("Balance_Sheet", "operatingleaseliabilitiesnoncurrent"),
    "OPLEASE_C": ("Balance_Sheet", "currentoperatinglease"),
    "EQUITY": ("Balance_Sheet", "totalshareholdersequity"),
    "TLE": ("Balance_Sheet", "totalliabilitiesand"),
    "RE": ("Balance_Sheet", "retainedearnings"),
    "ATL": ("Balance_Sheet", "airtrafficliability"),
    "LSC": ("Balance_Sheet", "subjecttocompromise"),
    "OCF": ("Cash_Flow", "netcash", "operating"),
    "CAPEX": ("Cash_Flow", "purchaseofproperty"),
    "FINCF": ("Cash_Flow", "netcash", "financing"),
    "INVCF": ("Cash_Flow", "netcash", "investing"),
    "DEBTIN": ("Cash_Flow", "issuanceoflongtermdebt"),
    "DEBTOUT": ("Cash_Flow", "paymentsondebt"),
    "SLB": ("Cash_Flow", "saleleaseback"),
    "EQIN": ("Cash_Flow", "issuanceofcommonstock"),
    "NETCHG": ("Cash_Flow", "netincrease"),
    "ENDCASH": ("Cash_Flow", "cashatend"),
    "NI_CF": ("Cash_Flow", "netincome"),
}

C, rows = {"FYRAW": FYRAW, "FY": FYRAW}, []
for key, (table, *frags) in LOOKUP.items():
    name = find_col(table, *frags)
    rows.append({"Key": key, "Table": table, "Column found": name or "NOT FOUND"})
    expr = f"CAST([{name}] AS float)" if name else "CAST(NULL AS float)"
    C[key] = expr                                   # unqualified, for single-table queries
    for alias, t in (("i", "Income_Statement"), ("b", "Balance_Sheet"), ("c", "Cash_Flow")):
        if t == table:
            C[f"{key}_{alias}"] = expr.replace("CAST([", f"CAST({alias}.[")  # table-qualified
display(pd.DataFrame(rows))
print("Fiscal year column:", FYRAW)

RESULTS = {}
def run(number, question, sql):
    """Fill in column names, run one query, show the question and the result."""
    text = sql
    for k in sorted(C, key=len, reverse=True):
        text = text.replace("{" + k + "}", C[k])
    display(Markdown(f"**SQL-{number}. {question}**"))
    df = pd.read_sql(text, conn)
    RESULTS[number] = df
    display(df)
    return df


# ==============================================================================
# A. Income statement (profitability and cost structure) — SQL-14 to SQL-21
# ==============================================================================

# ==============================================================================
# SQL-14 — How did revenue, operating margin and net margin change each year, and how fast did revenue grow?
# ==============================================================================
# SQL-14
# Question : How did revenue, operating margin and net margin change each year, and how fast did revenue grow?
# Technique: LAG window function for year-over-year growth
run(14, "How did revenue, operating margin and net margin change each year, and how fast did revenue grow?", """
SELECT Ticker,
       {FY} AS Fiscal_Year,
       {REV} AS Revenue_M,
       {NI} AS Net_Income_M,
       {OPINC} / NULLIF({REV},0) AS Operating_Margin,
       {NI} / NULLIF({REV},0) AS Net_Margin,
       ({REV} - LAG({REV}) OVER (PARTITION BY Ticker ORDER BY {FY}))
         / NULLIF(LAG({REV}) OVER (PARTITION BY Ticker ORDER BY {FY}),0) AS Revenue_Growth
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-15 — Where did each airline rank on net margin in every year?
# ==============================================================================
# SQL-15
# Question : Where did each airline rank on net margin in every year?
# Technique: CTE + RANK() partitioned by year
run(15, "Where did each airline rank on net margin in every year?", """
WITH m AS (
    SELECT Ticker, {FY} AS Fiscal_Year, {NI} / NULLIF({REV},0) AS Net_Margin
    FROM dbo.Income_Statement
)
SELECT Fiscal_Year, Ticker, Net_Margin,
       RANK() OVER (PARTITION BY Fiscal_Year ORDER BY Net_Margin DESC) AS Margin_Rank,
       Net_Margin - AVG(Net_Margin) OVER (PARTITION BY Fiscal_Year) AS Gap_vs_Peer_Avg
FROM m
ORDER BY Fiscal_Year, Margin_Rank;
""");


# ==============================================================================
# SQL-16 — What share of operating expenses went to fuel, labor, maintenance, aircraft rent and landing fees?
# ==============================================================================
# SQL-16
# Question : What share of operating expenses went to fuel, labor, maintenance, aircraft rent and landing fees?
# Technique: Ratio analysis of expense lines
run(16, "What share of operating expenses went to fuel, labor, maintenance, aircraft rent and landing fees?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {OPEX} AS Operating_Expenses_M,
       {FUEL}   / NULLIF({OPEX},0) AS Fuel_Share,
       {LABOR}  / NULLIF({OPEX},0) AS Labor_Share,
       {MAINT}  / NULLIF({OPEX},0) AS Maintenance_Share,
       {ARENT}  / NULLIF({OPEX},0) AS Aircraft_Rent_Share,
       {LANDING}/ NULLIF({OPEX},0) AS Landing_Fees_Share
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-17 — How large did each airline's cumulative profits or losses grow over the period?
# ==============================================================================
# SQL-17
# Question : How large did each airline's cumulative profits or losses grow over the period?
# Technique: Running total with SUM() OVER (ORDER BY ...)
run(17, "How large did each airline's cumulative profits or losses grow over the period?", """
SELECT Ticker, {FY} AS Fiscal_Year, {NI} AS Net_Income_M,
       SUM({NI}) OVER (PARTITION BY Ticker ORDER BY {FY}
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS Cumulative_Net_Income_M
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-18 — How dependent was each airline on non-ticket (fee) revenue versus passenger fares?
# ==============================================================================
# SQL-18
# Question : How dependent was each airline on non-ticket (fee) revenue versus passenger fares?
# Technique: Revenue mix ratio (ultra-low-cost fee model)
run(18, "How dependent was each airline on non-ticket (fee) revenue versus passenger fares?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {PAXREV} AS Passenger_Revenue_M,
       {OTHREV} AS Non_Ticket_Revenue_M,
       {PAXREV} / NULLIF({REV},0) AS Passenger_Share,
       {OTHREV} / NULLIF({REV},0) AS Non_Ticket_Share,
       CASE WHEN {PAXREV} IS NULL AND {OTHREV} IS NULL THEN 'Not reported separately this year'
            ELSE '' END AS Reporting_Note
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-19 — How heavy was each airline's interest burden, and could operating income cover it?
# ==============================================================================
# SQL-19
# Question : How heavy was each airline's interest burden, and could operating income cover it?
# Technique: Interest coverage ratio with CASE flag
run(19, "How heavy was each airline's interest burden, and could operating income cover it?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       ABS({INTEXP}) AS Interest_Expense_M,
       ABS({INTEXP}) / NULLIF({REV},0) AS Interest_to_Revenue,
       {OPINC} / NULLIF(ABS({INTEXP}),0) AS Interest_Coverage,
       CASE WHEN {OPINC} IS NULL OR {INTEXP} IS NULL THEN 'Missing data'
            WHEN {OPINC} / NULLIF(ABS({INTEXP}),0) < 1 THEN 'Cannot cover interest'
            WHEN {OPINC} / NULLIF(ABS({INTEXP}),0) < 3 THEN 'Thin coverage'
            ELSE 'Comfortable' END AS Coverage_Flag
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-20 — How much of each year's result came from one-time charges (impairment, restructuring, reorganization, special items)?
# ==============================================================================
# SQL-20
# Question : How much of each year's result came from one-time charges (impairment, restructuring, reorganization, special items)?
# Technique: ISNULL arithmetic across nullable line items
run(20, "How much of each year's result came from one-time charges (impairment, restructuring, reorganization, special items)?", """
SELECT Ticker, {FY} AS Fiscal_Year, {NI} AS Net_Income_M,
       ISNULL({IMPAIR},0) AS Impairment_M,
       ISNULL({RESTRUCT},0) AS Restructuring_M,
       ISNULL({REORG},0) AS Reorganization_M,
       ISNULL({SPECIAL},0) AS Special_Items_M,
       ISNULL({IMPAIR},0) + ISNULL({RESTRUCT},0) + ISNULL({REORG},0) + ISNULL({SPECIAL},0) AS Total_One_Time_M,
       {NI} + ISNULL({IMPAIR},0) + ISNULL({RESTRUCT},0) + ISNULL({REORG},0) + ISNULL({SPECIAL},0) AS Net_Income_Excl_One_Time_M
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-21 — Which expense lines grew the most from 2021 to 2025 for each airline?
# ==============================================================================
# SQL-21
# Question : Which expense lines grew the most from 2021 to 2025 for each airline?
# Technique: Unpivot with CROSS APPLY (VALUES ...) + conditional aggregation
run(21, "Which expense lines grew the most from 2021 to 2025 for each airline?", """
WITH lines AS (
    SELECT i.Ticker, {FY} AS Fiscal_Year, v.Expense_Line, v.Amount
    FROM dbo.Income_Statement i
    CROSS APPLY (VALUES ('Fuel', {FUEL}), ('Labor', {LABOR}), ('Maintenance', {MAINT}),
                        ('Aircraft rent', {ARENT}), ('Landing fees', {LANDING}),
                        ('Depreciation', {DEPR})) v(Expense_Line, Amount)
)
SELECT Ticker, Expense_Line,
       MAX(CASE WHEN Fiscal_Year = 2021 THEN Amount END) AS FY2021_M,
       MAX(CASE WHEN Fiscal_Year = 2025 THEN Amount END) AS FY2025_M,
       MAX(CASE WHEN Fiscal_Year = 2025 THEN Amount END)
         / NULLIF(MAX(CASE WHEN Fiscal_Year = 2021 THEN Amount END),0) - 1 AS Growth_2021_2025
FROM lines
GROUP BY Ticker, Expense_Line
ORDER BY Ticker, Growth_2021_2025 DESC;
""");


# ==============================================================================
# B. Balance sheet (liquidity, leverage and solvency) — SQL-22 to SQL-30
# ==============================================================================

# ==============================================================================
# SQL-22 — Did each airline have enough short-term assets to pay its short-term bills?
# ==============================================================================
# SQL-22
# Question : Did each airline have enough short-term assets to pay its short-term bills?
# Technique: Liquidity ratios (current ratio, cash ratio)
run(22, "Did each airline have enough short-term assets to pay its short-term bills?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {TCA} AS Current_Assets_M, {TCL} AS Current_Liabilities_M,
       {TCA} / NULLIF({TCL},0) AS Current_Ratio,
       (ISNULL({CASH},0) + ISNULL({STI},0)) / NULLIF({TCL},0) AS Cash_Ratio
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-23 — How leveraged was each airline (liabilities relative to assets and equity)?
# ==============================================================================
# SQL-23
# Question : How leveraged was each airline (liabilities relative to assets and equity)?
# Technique: Derived total liabilities + leverage ratios
run(23, "How leveraged was each airline (liabilities relative to assets and equity)?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {TA} AS Total_Assets_M,
       {TLE} - {EQUITY} AS Total_Liabilities_M,
       ({TLE} - {EQUITY}) / NULLIF({TA},0) AS Debt_to_Assets,
       ({TLE} - {EQUITY}) / NULLIF({EQUITY},0) AS Debt_to_Equity
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-24 — How much total debt (including leases) did each airline carry compared with its revenue?
# ==============================================================================
# SQL-24
# Question : How much total debt (including leases) did each airline carry compared with its revenue?
# Technique: JOIN balance sheet to income statement on Ticker + Fiscal Year
run(24, "How much total debt (including leases) did each airline carry compared with its revenue?", """
SELECT b.Ticker, b.{FYRAW} AS Fiscal_Year,
       ISNULL({LTD_b},0) + ISNULL({CURMAT_b},0) AS Debt_M,
       ISNULL({OPLEASE_NC_b},0) + ISNULL({OPLEASE_C_b},0) AS Operating_Lease_Liab_M,
       ISNULL({LTD_b},0) + ISNULL({CURMAT_b},0) + ISNULL({OPLEASE_NC_b},0) + ISNULL({OPLEASE_C_b},0) AS Total_Debt_Incl_Leases_M,
       (ISNULL({LTD_b},0) + ISNULL({CURMAT_b},0) + ISNULL({OPLEASE_NC_b},0) + ISNULL({OPLEASE_C_b},0))
         / NULLIF({REV_i},0) AS Debt_to_Revenue
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.{FYRAW} = b.{FYRAW}
ORDER BY b.Ticker, b.{FYRAW};
""");


# ==============================================================================
# SQL-25 — How did shareholders' equity change, and when did it turn negative?
# ==============================================================================
# SQL-25
# Question : How did shareholders' equity change, and when did it turn negative?
# Technique: LAG + CASE flag for negative equity
run(25, "How did shareholders' equity change, and when did it turn negative?", """
SELECT Ticker, {FY} AS Fiscal_Year, {EQUITY} AS Equity_M,
       {EQUITY} - LAG({EQUITY}) OVER (PARTITION BY Ticker ORDER BY {FY}) AS Change_in_Equity_M,
       CASE WHEN {EQUITY} IS NULL THEN 'Missing data'
            WHEN {EQUITY} < 0 THEN 'Negative equity' ELSE 'Positive' END AS Equity_Status
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-26 — How many days could each airline keep operating on its cash and short-term investments?
# ==============================================================================
# SQL-26
# Question : How many days could each airline keep operating on its cash and short-term investments?
# Technique: Days cash on hand (balance sheet joined to income statement)
run(26, "How many days could each airline keep operating on its cash and short-term investments?", """
SELECT b.Ticker, b.{FYRAW} AS Fiscal_Year,
       ISNULL({CASH_b},0) + ISNULL({STI_b},0) AS Liquidity_M,
       {OPEX_i} / 365.0 AS Daily_Operating_Cost_M,
       (ISNULL({CASH_b},0) + ISNULL({STI_b},0)) / NULLIF({OPEX_i} / 365.0, 0) AS Days_Cash_on_Hand
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.{FYRAW} = b.{FYRAW}
ORDER BY b.Ticker, b.{FYRAW};
""");


# ==============================================================================
# SQL-27 — How large were advance ticket sales (air traffic liability) relative to revenue? (a signal of future bookings)
# ==============================================================================
# SQL-27
# Question : How large were advance ticket sales (air traffic liability) relative to revenue? (a signal of future bookings)
# Technique: Air traffic liability expressed as days of revenue
run(27, "How large were advance ticket sales (air traffic liability) relative to revenue? (a signal of future bookings)", """
SELECT b.Ticker, b.{FYRAW} AS Fiscal_Year,
       {ATL_b} AS Air_Traffic_Liability_M,
       {ATL_b} / NULLIF({REV_i},0) AS ATL_to_Revenue,
       {ATL_b} / NULLIF({REV_i} / 365.0, 0) AS Days_of_Revenue_Booked_Ahead
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.{FYRAW} = b.{FYRAW}
ORDER BY b.Ticker, b.{FYRAW};
""");


# ==============================================================================
# SQL-28 — How efficiently did each airline use its assets (return on assets and asset turnover)?
# ==============================================================================
# SQL-28
# Question : How efficiently did each airline use its assets (return on assets and asset turnover)?
# Technique: ROA and asset turnover
run(28, "How efficiently did each airline use its assets (return on assets and asset turnover)?", """
SELECT b.Ticker, b.{FYRAW} AS Fiscal_Year,
       {NI_i} / NULLIF({TA_b},0) AS Return_on_Assets,
       {REV_i} / NULLIF({TA_b},0) AS Asset_Turnover
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.{FYRAW} = b.{FYRAW}
ORDER BY b.Ticker, b.{FYRAW};
""");


# ==============================================================================
# SQL-29 — When do bankruptcy markers (liabilities subject to compromise, accumulated deficit) appear on the balance sheet?
# ==============================================================================
# SQL-29
# Question : When do bankruptcy markers (liabilities subject to compromise, accumulated deficit) appear on the balance sheet?
# Technique: Distress indicators with CASE
run(29, "When do bankruptcy markers (liabilities subject to compromise, accumulated deficit) appear on the balance sheet?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {RE} AS Retained_Earnings_M,
       ISNULL({LSC},0) AS Liabilities_Subject_to_Compromise_M,
       CASE WHEN ISNULL({LSC},0) > 0 THEN 'In Chapter 11' ELSE '' END AS Bankruptcy_Flag,
       CASE WHEN {RE} < 0 THEN 'Accumulated deficit' ELSE '' END AS Deficit_Flag
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-30 — Each year, which airline was the most leveraged, and how far was each from the peer average?
# ==============================================================================
# SQL-30
# Question : Each year, which airline was the most leveraged, and how far was each from the peer average?
# Technique: DENSE_RANK + AVG() OVER partitioned by year
run(30, "Each year, which airline was the most leveraged, and how far was each from the peer average?", """
WITH d AS (
    SELECT Ticker, {FY} AS Fiscal_Year, ({TLE} - {EQUITY}) / NULLIF({TA},0) AS Debt_to_Assets
    FROM dbo.Balance_Sheet
)
SELECT Fiscal_Year, Ticker, Debt_to_Assets,
       DENSE_RANK() OVER (PARTITION BY Fiscal_Year ORDER BY Debt_to_Assets DESC) AS Leverage_Rank,
       Debt_to_Assets - AVG(Debt_to_Assets) OVER (PARTITION BY Fiscal_Year) AS Gap_vs_Peer_Avg
FROM d
ORDER BY Fiscal_Year, Leverage_Rank;
""");


# ==============================================================================
# C. Cash flow statement (cash generation and financing) — SQL-31 to SQL-36
# ==============================================================================

# ==============================================================================
# SQL-31 — Did each airline generate free cash flow after paying for aircraft and equipment?
# ==============================================================================
# SQL-31
# Question : Did each airline generate free cash flow after paying for aircraft and equipment?
# Technique: Free cash flow = operating cash flow - capex; plus operating + all investing cash flow where capex is missing
run(31, "Did each airline generate free cash flow after paying for aircraft and equipment?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {OCF} AS Operating_Cash_Flow_M,
       ABS(NULLIF({CAPEX},0)) AS Capex_M,
       {OCF} - ABS(NULLIF({CAPEX},0)) AS Free_Cash_Flow_M,          -- blank when capex isn't reported on this line
       {INVCF} AS Net_Investing_Cash_Flow_M,
       {OCF} + {INVCF} AS FCF_After_All_Investing_M,                -- complete for every airline-year
       CASE WHEN NULLIF({CAPEX},0) IS NULL THEN 'Capex not reported on this line' ELSE '' END AS Capex_Note
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-32 — What was each airline's cumulative free cash flow and free-cash-flow margin?
# ==============================================================================
# SQL-32
# Question : What was each airline's cumulative free cash flow and free-cash-flow margin?
# Technique: CTE + running SUM + join to revenue
run(32, "What was each airline's cumulative free cash flow and free-cash-flow margin?", """
WITH f AS (
    SELECT c.Ticker, c.{FYRAW} AS Fiscal_Year,
           {OCF_c} - ABS(NULLIF({CAPEX_c},0)) AS FCF_M,
           {OCF_c} + {INVCF_c} AS FCF_All_Investing_M,
           {REV_i} AS Revenue_M
    FROM dbo.Cash_Flow c
    JOIN dbo.Income_Statement i ON i.Ticker = c.Ticker AND i.{FYRAW} = c.{FYRAW}
)
SELECT Ticker, Fiscal_Year, FCF_M, FCF_All_Investing_M,
       FCF_M / NULLIF(Revenue_M,0) AS FCF_Margin,
       FCF_All_Investing_M / NULLIF(Revenue_M,0) AS FCF_All_Investing_Margin,
       SUM(FCF_All_Investing_M) OVER (PARTITION BY Ticker ORDER BY Fiscal_Year
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS Cumulative_FCF_All_Investing_M
FROM f
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-33 — Was each airline borrowing more than it repaid (net new debt)?
# ==============================================================================
# SQL-33
# Question : Was each airline borrowing more than it repaid (net new debt)?
# Technique: Net borrowing from financing activities
run(33, "Was each airline borrowing more than it repaid (net new debt)?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       ISNULL({DEBTIN},0) AS Debt_Issued_M,
       ABS(ISNULL({DEBTOUT},0)) AS Debt_Repaid_M,
       ISNULL({DEBTIN},0) - ABS(ISNULL({DEBTOUT},0)) AS Net_Borrowing_M,
       {FINCF} AS Net_Financing_Cash_Flow_M
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-34 — How well did reported profit turn into actual cash (earnings quality)?
# ==============================================================================
# SQL-34
# Question : How well did reported profit turn into actual cash (earnings quality)?
# Technique: Cash conversion ratio with CASE
run(34, "How well did reported profit turn into actual cash (earnings quality)?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {NI_CF} AS Net_Income_M, {OCF} AS Operating_Cash_Flow_M,
       {OCF} - {NI_CF} AS Cash_Minus_Profit_M,
       CASE WHEN {OCF} IS NULL OR {NI_CF} IS NULL THEN 'Missing data'
            WHEN {OCF} < 0 AND {NI_CF} < 0 THEN 'Losing money and burning cash'
            WHEN {OCF} < 0 THEN 'Burning cash'
            WHEN {NI_CF} < 0 THEN 'Accounting loss, cash positive'
            ELSE 'Profitable and cash positive' END AS Cash_Profile
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-35 — How did each airline's year-end cash balance change from one year to the next?
# ==============================================================================
# SQL-35
# Question : How did each airline's year-end cash balance change from one year to the next?
# Technique: LAG on ending cash + percent change
run(35, "How did each airline's year-end cash balance change from one year to the next?", """
SELECT Ticker, {FY} AS Fiscal_Year,
       {ENDCASH} AS Ending_Cash_M,
       {NETCHG} AS Net_Change_in_Cash_M,
       {ENDCASH} / NULLIF(LAG({ENDCASH}) OVER (PARTITION BY Ticker ORDER BY {FY}),0) - 1 AS Pct_Change_in_Cash
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
""");


# ==============================================================================
# SQL-36 — How much did each airline rely on 'distress financing' (sale-leasebacks, new stock, new debt) relative to revenue?
# ==============================================================================
# SQL-36
# Question : How much did each airline rely on 'distress financing' (sale-leasebacks, new stock, new debt) relative to revenue?
# Technique: Financing sources as a share of revenue (cash flow joined to income statement)
run(36, "How much did each airline rely on 'distress financing' (sale-leasebacks, new stock, new debt) relative to revenue?", """
SELECT c.Ticker, c.{FYRAW} AS Fiscal_Year,
       ISNULL({SLB_c},0) AS Sale_Leaseback_M,
       ISNULL({EQIN_c},0) AS Equity_Issued_M,
       ISNULL({DEBTIN_c},0) AS Debt_Issued_M,
       (ISNULL({SLB_c},0) + ISNULL({EQIN_c},0) + ISNULL({DEBTIN_c},0)) / NULLIF({REV_i},0) AS External_Financing_to_Revenue
FROM dbo.Cash_Flow c
JOIN dbo.Income_Statement i ON i.Ticker = c.Ticker AND i.{FYRAW} = c.{FYRAW}
ORDER BY c.Ticker, c.{FYRAW};
""");


# ==============================================================================
# D. Operations joined to financials — SQL-37 to SQL-42
# ==============================================================================

# ==============================================================================
# SQL-37 — How much revenue, cost and profit did each airline earn per scheduled domestic flight?
# ==============================================================================
# SQL-37
# Question : How much revenue, cost and profit did each airline earn per scheduled domestic flight?
# Technique: Flights aggregated in a CTE, joined to income statement (full years only)
run(37, "How much revenue, cost and profit did each airline earn per scheduled domestic flight?", """
WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
)
SELECT o.Ticker, o.yr AS Fiscal_Year, o.flights,
       {REV_i} * 1e6 / NULLIF(o.flights,0) AS Revenue_per_Flight_USD,
       {OPEX_i} * 1e6 / NULLIF(o.flights,0) AS Cost_per_Flight_USD,
       {NI_i} * 1e6 / NULLIF(o.flights,0) AS Net_Income_per_Flight_USD
FROM ops o
JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.{FYRAW} = o.yr
WHERE o.months = 12
ORDER BY o.Ticker, o.yr;
""");


# ==============================================================================
# SQL-38 — Roughly how much revenue was at risk from cancelled flights each year?
# ==============================================================================
# SQL-38
# Question : Roughly how much revenue was at risk from cancelled flights each year?
# Technique: Estimated lost revenue = cancelled flights x revenue per flight
run(38, "Roughly how much revenue was at risk from cancelled flights each year?", """
WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
)
SELECT o.Ticker, o.yr AS Fiscal_Year, o.cancelled AS Cancelled_Flights,
       1.0 * o.cancelled / NULLIF(o.flights,0) AS Cancellation_Rate,
       o.cancelled * ({REV_i} * 1e6 / NULLIF(o.flights,0)) / 1e6 AS Est_Revenue_at_Risk_M,
       (o.cancelled * ({REV_i} * 1e6 / NULLIF(o.flights,0)) / 1e6) / NULLIF(ABS({NI_i}),0) AS At_Risk_vs_Abs_Net_Income
FROM ops o
JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.{FYRAW} = o.yr
WHERE o.months = 12
ORDER BY o.Ticker, o.yr;
""");


# ==============================================================================
# SQL-39 — Did revenue grow faster or slower than flight volume each year?
# ==============================================================================
# SQL-39
# Question : Did revenue grow faster or slower than flight volume each year?
# Technique: Two LAG growth rates compared side by side
run(39, "Did revenue grow faster or slower than flight volume each year?", """
WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
),
j AS (
    SELECT o.Ticker, o.yr, o.flights, {REV_i} AS Revenue_M
    FROM ops o
    JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.{FYRAW} = o.yr
    WHERE o.months = 12
)
SELECT Ticker, yr AS Fiscal_Year, flights, Revenue_M,
       1.0 * flights / NULLIF(LAG(flights) OVER (PARTITION BY Ticker ORDER BY yr),0) - 1 AS Flight_Growth,
       Revenue_M / NULLIF(LAG(Revenue_M) OVER (PARTITION BY Ticker ORDER BY yr),0) - 1 AS Revenue_Growth
FROM j
ORDER BY Ticker, yr;
""");


# ==============================================================================
# SQL-40 — What was each airline's Altman Z''-score (bankruptcy risk) each year?
# ==============================================================================
# SQL-40
# Question : What was each airline's Altman Z''-score (bankruptcy risk) each year?
# Technique: Altman Z'' (non-manufacturing) from balance sheet + income statement; CASE risk zones
run(40, "What was each airline's Altman Z''-score (bankruptcy risk) each year?", """
WITH z AS (
    SELECT b.Ticker, b.{FYRAW} AS Fiscal_Year,
           ({TCA_b} - {TCL_b}) / NULLIF({TA_b},0) AS X1_Working_Capital,
           {RE_b} / NULLIF({TA_b},0) AS X2_Retained_Earnings,
           {OPINC_i} / NULLIF({TA_b},0) AS X3_EBIT,
           {EQUITY_b} / NULLIF({TLE_b} - {EQUITY_b},0) AS X4_Equity_to_Liabilities
    FROM dbo.Balance_Sheet b
    JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.{FYRAW} = b.{FYRAW}
)
SELECT z.*, s.Z_Score,
       CASE WHEN s.Z_Score IS NULL THEN 'Missing data'
            WHEN s.Z_Score > 2.6 THEN 'Safe'
            WHEN s.Z_Score >= 1.1 THEN 'Grey zone'
            ELSE 'Distress' END AS Risk_Zone
FROM z
CROSS APPLY (SELECT 6.56 * z.X1_Working_Capital + 3.26 * z.X2_Retained_Earnings
                    + 6.72 * z.X3_EBIT + 1.05 * z.X4_Equity_to_Liabilities AS Z_Score) s
ORDER BY z.Ticker, z.Fiscal_Year;
""");


# ==============================================================================
# SQL-41 — Overall scorecard: how did each airline rank on punctuality, profitability and liquidity each year?
# ==============================================================================
# SQL-41
# Question : Overall scorecard: how did each airline rank on punctuality, profitability and liquidity each year?
# Technique: Multiple CTEs + three RANK() columns + average rank
run(41, "Overall scorecard: how did each airline rank on punctuality, profitability and liquidity each year?", """
WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
),
j AS (
    SELECT o.Ticker, o.yr,
           1 - 1.0 * o.delayed15 / NULLIF(o.flown,0) AS On_Time_Rate,
           {NI_i} / NULLIF({REV_i},0) AS Net_Margin,
           {TCA_b} / NULLIF({TCL_b},0) AS Current_Ratio
    FROM ops o
    JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.{FYRAW} = o.yr
    JOIN dbo.Balance_Sheet  b ON b.Ticker = o.Ticker AND b.{FYRAW} = o.yr
    WHERE o.months = 12
),
r AS (
    SELECT *,
           RANK() OVER (PARTITION BY yr ORDER BY On_Time_Rate DESC) AS Rank_On_Time,
           RANK() OVER (PARTITION BY yr ORDER BY Net_Margin DESC)   AS Rank_Margin,
           RANK() OVER (PARTITION BY yr ORDER BY Current_Ratio DESC) AS Rank_Liquidity
    FROM j
)
SELECT yr AS Fiscal_Year, Ticker, On_Time_Rate, Net_Margin, Current_Ratio,
       Rank_On_Time, Rank_Margin, Rank_Liquidity,
       (Rank_On_Time + Rank_Margin + Rank_Liquidity) / 3.0 AS Average_Rank
FROM r
ORDER BY Fiscal_Year, Average_Rank;
""");


# ==============================================================================
# SQL-42 — Did airlines that spent a larger share of costs on maintenance also have more airline-caused (carrier) delay?
# ==============================================================================
# SQL-42
# Question : Did airlines that spent a larger share of costs on maintenance also have more airline-caused (carrier) delay?
# Technique: Ops CTE joined to income statement; carrier delay minutes per flight vs maintenance share
run(42, "Did airlines that spent a larger share of costs on maintenance also have more airline-caused (carrier) delay?", """
WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
)
SELECT o.Ticker, o.yr AS Fiscal_Year,
       {MAINT_i} / NULLIF({OPEX_i},0) AS Maintenance_Cost_Share,
       o.carrier_delay_min / NULLIF(o.flown,0) AS Carrier_Delay_Min_per_Flight,
       {MAINT_i} * 1e6 / NULLIF(o.flights,0) AS Maintenance_Cost_per_Flight_USD
FROM ops o
JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.{FYRAW} = o.yr
WHERE o.months = 12
ORDER BY Maintenance_Cost_Share DESC;
""");


# ==============================================================================
# E. Operations, routes and competition — SQL-43 to SQL-53
# ==============================================================================

# ==============================================================================
# SQL-43 — What caused the delay minutes at each airline (carrier, weather, air traffic system, security, late aircraft)?
# ==============================================================================
# SQL-43
# Question : What caused the delay minutes at each airline (carrier, weather, air traffic system, security, late aircraft)?
# Technique: Delay-cause mix as shares of total delay minutes
run(43, "What caused the delay minutes at each airline (carrier, weather, air traffic system, security, late aircraft)?", """
WITH d AS (
    SELECT Ticker,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float))       AS Carrier,
           SUM(CAST(ISNULL(Weather_Delay,0) AS float))       AS Weather,
           SUM(CAST(ISNULL(NAS_Delay,0) AS float))           AS NAS,
           SUM(CAST(ISNULL(Security_Delay,0) AS float))      AS Security,
           SUM(CAST(ISNULL(Late_Aircraft_Delay,0) AS float)) AS Late_Aircraft
    FROM dbo.Flights
    GROUP BY Ticker
)
SELECT Ticker,
       Carrier / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)       AS Carrier_Share,
       Weather / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)       AS Weather_Share,
       NAS / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)           AS NAS_Share,
       Security / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)      AS Security_Share,
       Late_Aircraft / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0) AS Late_Aircraft_Share
FROM d
ORDER BY Ticker;
""");


# ==============================================================================
# SQL-44 — Why were flights cancelled at each airline?
# ==============================================================================
# SQL-44
# Question : Why were flights cancelled at each airline?
# Technique: LEFT JOIN to Cancellation_Key + share via SUM() OVER
run(44, "Why were flights cancelled at each airline?", """
SELECT f.Ticker,
       ISNULL(k.Description, f.Cancellation_Code) AS Cancellation_Reason,
       COUNT(*) AS Cancelled_Flights,
       1.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY f.Ticker) AS Share_of_Airline_Cancellations
FROM dbo.Flights f
LEFT JOIN dbo.Cancellation_Key k ON k.Code = f.Cancellation_Code
WHERE ISNULL(f.Cancelled,0) = 1
GROUP BY f.Ticker, ISNULL(k.Description, f.Cancellation_Code)
ORDER BY f.Ticker, Cancelled_Flights DESC;
""");


# ==============================================================================
# SQL-45 — What were Spirit's 10 busiest routes in 2024, and how punctual were they?
# ==============================================================================
# SQL-45
# Question : What were Spirit's 10 busiest routes in 2024, and how punctual were they?
# Technique: TOP + double join to Airport_Key for origin and destination names
run(45, "What were Spirit's 10 busiest routes in 2024, and how punctual were they?", """
SELECT TOP (10)
       f.Origin, f.Destination,
       o.Description AS Origin_Airport, d.Description AS Destination_Airport,
       COUNT(*) AS Flights,
       AVG(CASE WHEN ISNULL(f.Cancelled,0) = 0 AND ISNULL(f.Diverted,0) = 0
                THEN CASE WHEN f.Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
FROM dbo.Flights f
LEFT JOIN dbo.Airport_Key o ON o.Code = f.Origin
LEFT JOIN dbo.Airport_Key d ON d.Code = f.Destination
WHERE f.Ticker = 'SAVE' AND f.Flight_Date >= '2024-01-01' AND f.Flight_Date < '2025-01-01'
GROUP BY f.Origin, f.Destination, o.Description, d.Description
ORDER BY Flights DESC;
""");


# ==============================================================================
# SQL-46 — Which Spirit routes (1,000+ flights) had the worst delay rates over the whole period?
# ==============================================================================
# SQL-46
# Question : Which Spirit routes (1,000+ flights) had the worst delay rates over the whole period?
# Technique: GROUP BY + HAVING threshold + TOP ordered by rate
run(46, "Which Spirit routes (1,000+ flights) had the worst delay rates over the whole period?", """
SELECT TOP (10)
       Origin, Destination, COUNT(*) AS Flights,
       AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate,
       AVG(CAST(ISNULL(Cancelled,0) AS float)) AS Cancellation_Rate
FROM dbo.Flights
WHERE Ticker = 'SAVE'
GROUP BY Origin, Destination
HAVING COUNT(*) >= 1000
ORDER BY Delay_Rate DESC;
""");


# ==============================================================================
# SQL-47 — On routes where Spirit and Frontier competed head-to-head in 2024, who was more punctual?
# ==============================================================================
# SQL-47
# Question : On routes where Spirit and Frontier competed head-to-head in 2024, who was more punctual?
# Technique: Two carrier CTEs joined on route (competitor overlap)
run(47, "On routes where Spirit and Frontier competed head-to-head in 2024, who was more punctual?", """
WITH r AS (
    SELECT Ticker, Origin, Destination, COUNT(*) AS Flights,
           AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                    THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
    FROM dbo.Flights
    WHERE Ticker IN ('SAVE','ULCC') AND Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
    GROUP BY Ticker, Origin, Destination
)
SELECT s.Origin, s.Destination,
       s.Flights AS Spirit_Flights, f.Flights AS Frontier_Flights,
       s.Delay_Rate AS Spirit_Delay_Rate, f.Delay_Rate AS Frontier_Delay_Rate,
       CASE WHEN s.Delay_Rate < f.Delay_Rate THEN 'Spirit'
            WHEN s.Delay_Rate > f.Delay_Rate THEN 'Frontier' ELSE 'Tie' END AS More_Punctual
FROM r s
JOIN r f ON f.Origin = s.Origin AND f.Destination = s.Destination AND f.Ticker = 'ULCC'
WHERE s.Ticker = 'SAVE' AND s.Flights >= 200 AND f.Flights >= 200
ORDER BY s.Flights + f.Flights DESC;
""");


# ==============================================================================
# SQL-48 — How many aircraft did each airline actually fly each month, and how hard was each aircraft used?
# ==============================================================================
# SQL-48
# Question : How many aircraft did each airline actually fly each month, and how hard was each aircraft used?
# Technique: COUNT(DISTINCT Tail_Num) as an active-fleet proxy; flights per aircraft per day
run(48, "How many aircraft did each airline actually fly each month, and how hard was each aircraft used?", """
SELECT Ticker,
       DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1) AS Month_Start,
       COUNT(DISTINCT Tail_Num) AS Active_Aircraft,
       1.0 * COUNT(*) / NULLIF(COUNT(DISTINCT Tail_Num),0)
           / DAY(EOMONTH(MIN(Flight_Date))) AS Flights_per_Aircraft_per_Day
FROM dbo.Flights
WHERE ISNULL(Cancelled,0) = 0 AND NULLIF(LTRIM(RTRIM(Tail_Num)),'') IS NOT NULL
GROUP BY Ticker, DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1)
ORDER BY Ticker, Month_Start;
""");


# ==============================================================================
# SQL-49 — For Spirit in 2024, how much more likely was a flight to be late if the same aircraft's previous flight that day was late?
# ==============================================================================
# SQL-49
# Question : For Spirit in 2024, how much more likely was a flight to be late if the same aircraft's previous flight that day was late?
# Technique: LAG over each aircraft's daily sequence (delay propagation)
run(49, "For Spirit in 2024, how much more likely was a flight to be late if the same aircraft's previous flight that day was late?", """
WITH s AS (
    SELECT CASE WHEN Arrival_Delay >= 15 THEN 1 ELSE 0 END AS Late,
           LAG(CASE WHEN Arrival_Delay >= 15 THEN 1 ELSE 0 END)
               OVER (PARTITION BY Tail_Num, Flight_Date ORDER BY TRY_CONVERT(int, CRS_Departure_Time)) AS Prev_Late
    FROM dbo.Flights
    WHERE Ticker = 'SAVE' AND Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
      AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay IS NOT NULL
      AND NULLIF(LTRIM(RTRIM(Tail_Num)),'') IS NOT NULL
)
SELECT CASE WHEN Prev_Late = 1 THEN 'Previous flight late (15+ min)'
            ELSE 'Previous flight on time' END AS Previous_Flight,
       COUNT(*) AS Flights,
       AVG(1.0 * Late) AS Share_Late
FROM s
WHERE Prev_Late IS NOT NULL
GROUP BY Prev_Late
ORDER BY Prev_Late DESC;
""");


# ==============================================================================
# SQL-50 — How did monthly flight volume trend for each airline (3-month moving average and change vs. same month last year)?
# ==============================================================================
# SQL-50
# Question : How did monthly flight volume trend for each airline (3-month moving average and change vs. same month last year)?
# Technique: Moving average (ROWS BETWEEN) + LAG(…, 12) for year-over-year
run(50, "How did monthly flight volume trend for each airline (3-month moving average and change vs. same month last year)?", """
WITH m AS (
    SELECT Ticker, DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1) AS Month_Start, COUNT(*) AS Flights
    FROM dbo.Flights
    GROUP BY Ticker, DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1)
)
SELECT Ticker, Month_Start, Flights,
       AVG(1.0 * Flights) OVER (PARTITION BY Ticker ORDER BY Month_Start
                                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Moving_Avg_3M,
       1.0 * Flights / NULLIF(LAG(Flights, 12) OVER (PARTITION BY Ticker ORDER BY Month_Start),0) - 1 AS YoY_Change
FROM m
ORDER BY Ticker, Month_Start;
""");


# ==============================================================================
# SQL-51 — At what times of day and days of the week were Spirit flights most likely to be delayed?
# ==============================================================================
# SQL-51
# Question : At what times of day and days of the week were Spirit flights most likely to be delayed?
# Technique: DATENAME/DATEPART grouping on scheduled departure
run(51, "At what times of day and days of the week were Spirit flights most likely to be delayed?", """
SELECT DATENAME(weekday, Flight_Date) AS Day_of_Week,
       DATEPART(weekday, Flight_Date) AS Day_Num,
       CASE WHEN CRS_Departure_Time < 900  THEN '1. Before 9 AM'
            WHEN CRS_Departure_Time < 1300 THEN '2. 9 AM - 1 PM'
            WHEN CRS_Departure_Time < 1700 THEN '3. 1 PM - 5 PM'
            WHEN CRS_Departure_Time < 2100 THEN '4. 5 PM - 9 PM'
            ELSE '5. After 9 PM' END AS Departure_Window,
       COUNT(*) AS Flights,
       AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
FROM dbo.Flights
WHERE Ticker = 'SAVE'
GROUP BY DATENAME(weekday, Flight_Date), DATEPART(weekday, Flight_Date),
         CASE WHEN CRS_Departure_Time < 900  THEN '1. Before 9 AM'
              WHEN CRS_Departure_Time < 1300 THEN '2. 9 AM - 1 PM'
              WHEN CRS_Departure_Time < 1700 THEN '3. 1 PM - 5 PM'
              WHEN CRS_Departure_Time < 2100 THEN '4. 5 PM - 9 PM'
              ELSE '5. After 9 PM' END
ORDER BY Day_Num, Departure_Window;
""");


# ==============================================================================
# SQL-52 — What did the full distribution of arrival delays look like for each airline in 2024 (median, 75th, 90th, 99th percentile)?
# ==============================================================================
# SQL-52
# Question : What did the full distribution of arrival delays look like for each airline in 2024 (median, 75th, 90th, 99th percentile)?
# Technique: PERCENTILE_CONT ... WITHIN GROUP ... OVER (PARTITION BY)
run(52, "What did the full distribution of arrival delays look like for each airline in 2024 (median, 75th, 90th, 99th percentile)?", """
SELECT DISTINCT Ticker,
       PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS Median_Delay,
       PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS P75_Delay,
       PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS P90_Delay,
       PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS P99_Delay
FROM dbo.Flights
WHERE Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
  AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay IS NOT NULL
ORDER BY Ticker;
""");


# ==============================================================================
# SQL-53 — At Spirit's five busiest airports, what share of the four carriers' flights did each airline operate each year?
# ==============================================================================
# SQL-53
# Question : At Spirit's five busiest airports, what share of the four carriers' flights did each airline operate each year?
# Technique: Market share with SUM() OVER (PARTITION BY year, airport) + TOP-5 subquery
run(53, "At Spirit's five busiest airports, what share of the four carriers' flights did each airline operate each year?", """
WITH top5 AS (
    SELECT TOP (5) Origin
    FROM dbo.Flights
    WHERE Ticker = 'SAVE'
    GROUP BY Origin
    ORDER BY COUNT(*) DESC
),
a AS (
    SELECT YEAR(f.Flight_Date) AS yr, f.Origin, f.Ticker, COUNT(*) AS Flights
    FROM dbo.Flights f
    JOIN top5 t ON t.Origin = f.Origin
    GROUP BY YEAR(f.Flight_Date), f.Origin, f.Ticker
)
SELECT Origin, yr AS Year, Ticker, Flights,
       1.0 * Flights / SUM(Flights) OVER (PARTITION BY yr, Origin) AS Share_of_4_Carriers
FROM a
ORDER BY Origin, yr, Share_of_4_Carriers DESC;
""");


# ==============================================================================
# Library summary: how many of SQL-14 to SQL-53 ran
# ==============================================================================
print(f"Queries run successfully: {len(RESULTS)} of 40")
missing = [n for n in range(14, 54) if n not in RESULTS]
print("Not yet run:", missing if missing else "none")


# ==============================================================================
# Financial Charts
# ==============================================================================

# ==============================================================================
# R29 — Financial health charts: Altman Z-score, current ratio, debt-to-assets, days of cash
# ==============================================================================
# R29 — Financial health dashboard: bankruptcy risk, liquidity, leverage, cash runway
# Inputs : RESULTS from the SQL Query Library (SQL-40 Altman Z, SQL-22 liquidity, SQL-23 leverage, SQL-26 days of cash)
# Output : 2 x 2 chart grid comparing Spirit with American, Frontier and Allegiant
need_29 = [40, 22, 23, 26]
missing_29 = [n for n in need_29 if n not in RESULTS]
if missing_29:
    raise RuntimeError(f"Run the SQL Query Library first (missing SQL-{missing_29}).")

panels_29 = [(40, "Z_Score", "Altman Z''-score (higher = safer)"),
             (22, "Current_Ratio", "Current ratio (current assets / current liabilities)"),
             (23, "Debt_to_Assets", "Debt-to-assets (total liabilities / total assets)"),
             (26, "Days_Cash_on_Hand", "Days of cash on hand")]
fig, axes = plt.subplots(2, 2, figsize=(14, 9))
for ax, (q_29, col, title) in zip(axes.ravel(), panels_29):
    d = RESULTS[q_29].copy()
    d[col] = pd.to_numeric(d[col], errors="coerce")
    for ticker, g in d.sort_values("Fiscal_Year").groupby("Ticker"):
        ax.plot(g["Fiscal_Year"], g[col], marker="o", lw=3 if ticker == "SAVE" else 1.5,
                label="Spirit (SAVE)" if ticker == "SAVE" else ticker)
    if col == "Z_Score":
        ax.axhspan(ax.get_ylim()[0], 1.1, color="red", alpha=0.08)
        ax.axhline(1.1, color="red", ls="--", lw=1); ax.axhline(2.6, color="green", ls="--", lw=1)
        ax.text(ax.get_xlim()[0], 1.1, " distress zone below 1.1", va="top", color="red", fontsize=9)
    if col == "Current_Ratio":
        ax.axhline(1.0, color="gray", ls="--", lw=1)
    ax.set(title=f"{title} (SQL-{q_29})", xlabel="Fiscal year")
    ax.grid(alpha=0.25); ax.legend(fontsize=8)
plt.tight_layout(); plt.show()

z_29 = RESULTS[40][["Ticker", "Fiscal_Year", "Z_Score", "Risk_Zone"]]
display(z_29.pivot(index="Fiscal_Year", columns="Ticker", values="Risk_Zone"))


# ==============================================================================
# R30 — Free cash flow and cost structure by airline
# ==============================================================================
# R30 — Cash generation and cost structure: where did Spirit's money go?
# Inputs : RESULTS from the SQL Query Library (SQL-31 free cash flow, SQL-16 cost shares)
# Note   : free cash flow here = operating + all investing cash flow, because Spirit's capex line is blank in some years
# Output : free cash flow by airline-year; cost-structure comparison for the latest full year
need_30 = [31, 16]
missing_30 = [n for n in need_30 if n not in RESULTS]
if missing_30:
    raise RuntimeError(f"Run the SQL Query Library first (missing SQL-{missing_30}).")

fcf_30 = RESULTS[31].copy()
fcf_30["FCF_After_All_Investing_M"] = pd.to_numeric(fcf_30["FCF_After_All_Investing_M"], errors="coerce")
pivot_30 = fcf_30.pivot(index="Fiscal_Year", columns="Ticker", values="FCF_After_All_Investing_M")

cost_30 = RESULTS[16].copy()
share_cols_30 = ["Fuel_Share", "Labor_Share", "Maintenance_Share", "Aircraft_Rent_Share", "Landing_Fees_Share"]
cost_30[share_cols_30] = cost_30[share_cols_30].apply(pd.to_numeric, errors="coerce")
counts_30 = cost_30.dropna(subset=share_cols_30).groupby("Fiscal_Year")["Ticker"].nunique()
year_30 = int(counts_30[counts_30 == counts_30.max()].index.max())   # latest year with every airline reporting
latest_30 = cost_30[cost_30.Fiscal_Year == year_30].set_index("Ticker")[share_cols_30] * 100

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 5.5))
pivot_30.plot(kind="bar", ax=ax1)
ax1.axhline(0, color="black", lw=1)
ax1.set(title="Free cash flow: operating + investing cash flow (USD millions, SQL-31)", xlabel="Fiscal year", ylabel="USD millions")
latest_30.rename(columns=lambda c: c.replace("_Share", "").replace("_", " ")).T.plot(kind="bar", ax=ax2)
ax2.set(title=f"Cost structure in {year_30}: share of operating expenses (SQL-16)", ylabel="% of operating expenses", xlabel="")
ax2.tick_params(axis="x", rotation=0)
plt.tight_layout(); plt.show()

display(pivot_30.round(1))
display(latest_30.round(1))

no_capex_30 = fcf_30.loc[fcf_30["Capex_Note"].fillna("") != "", ["Ticker", "Fiscal_Year"]]
if len(no_capex_30):
    print("Capex isn't reported on its usual line for:", ", ".join(f"{t} {y}" for t, y in no_capex_30.values),
          "- the chart uses operating + all investing cash flow so every year stays comparable.")


# ==============================================================================
# Financial Analysis - Interpretation (SQL-14 to SQL-53, R29, R30)
# ==============================================================================

# ==============================================================================
# Overall Conclusion
# ==============================================================================
