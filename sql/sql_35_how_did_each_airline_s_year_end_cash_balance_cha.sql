-- SQL-35: How did each airline's year-end cash balance change from one year to the next?
-- Section: Library C: cash flow statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.
-- Column names marked * in sql/COLUMN_MAP.md were rebuilt from the data dictionary; run src/run_sql.py --check to confirm them.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Cash_at_end_of_period_incl_restricted_cash_from_2019] AS float) AS Ending_Cash_M,
       CAST([Net_increase_decrease_in_cash_incl_restricted_cash_from_2019] AS float) AS Net_Change_in_Cash_M,
       CAST([Cash_at_end_of_period_incl_restricted_cash_from_2019] AS float) / NULLIF(LAG(CAST([Cash_at_end_of_period_incl_restricted_cash_from_2019] AS float)) OVER (PARTITION BY Ticker ORDER BY [Fiscal_Year]),0) - 1 AS Pct_Change_in_Cash
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
