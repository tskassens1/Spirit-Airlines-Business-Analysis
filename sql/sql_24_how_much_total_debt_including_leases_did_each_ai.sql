-- SQL-24: How much total debt (including leases) did each airline carry compared with its revenue?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.
-- Column names marked * in sql/COLUMN_MAP.md were rebuilt from the data dictionary; run src/run_sql.py --check to confirm them.

SELECT b.Ticker, b.[Fiscal_Year] AS Fiscal_Year,
       ISNULL(CAST(b.[Long_term_debt_less_current_maturities_incl_finance_leases_from_2018] AS float),0) + ISNULL(CAST(b.[Current_maturities_of_long_term_debt_and_finance_leases] AS float),0) AS Debt_M,
       ISNULL(CAST(b.[Operating_lease_liabilities_noncurrent] AS float),0) + ISNULL(CAST(b.[Current_operating_lease_liabilities] AS float),0) AS Operating_Lease_Liab_M,
       ISNULL(CAST(b.[Long_term_debt_less_current_maturities_incl_finance_leases_from_2018] AS float),0) + ISNULL(CAST(b.[Current_maturities_of_long_term_debt_and_finance_leases] AS float),0) + ISNULL(CAST(b.[Operating_lease_liabilities_noncurrent] AS float),0) + ISNULL(CAST(b.[Current_operating_lease_liabilities] AS float),0) AS Total_Debt_Incl_Leases_M,
       (ISNULL(CAST(b.[Long_term_debt_less_current_maturities_incl_finance_leases_from_2018] AS float),0) + ISNULL(CAST(b.[Current_maturities_of_long_term_debt_and_finance_leases] AS float),0) + ISNULL(CAST(b.[Operating_lease_liabilities_noncurrent] AS float),0) + ISNULL(CAST(b.[Current_operating_lease_liabilities] AS float),0))
         / NULLIF(CAST(i.[Total_operating_revenues] AS float),0) AS Debt_to_Revenue
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.[Fiscal_Year] = b.[Fiscal_Year]
ORDER BY b.Ticker, b.[Fiscal_Year];
