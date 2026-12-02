-- SQL-36: How much did each airline rely on 'distress financing' (sale-leasebacks, new stock, new debt) relative to revenue?
-- Section: Library C: cash flow statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.
-- Column names marked * in sql/COLUMN_MAP.md were rebuilt from the data dictionary; run src/run_sql.py --check to confirm them.

SELECT c.Ticker, c.[Fiscal_Year] AS Fiscal_Year,
       ISNULL(CAST(c.[Proceeds_from_sale_leaseback_financing] AS float),0) AS Sale_Leaseback_M,
       ISNULL(CAST(c.[Proceeds_from_issuance_of_common_stock_other_equity] AS float),0) AS Equity_Issued_M,
       ISNULL(CAST(c.[Proceeds_from_issuance_of_long_term_debt] AS float),0) AS Debt_Issued_M,
       (ISNULL(CAST(c.[Proceeds_from_sale_leaseback_financing] AS float),0) + ISNULL(CAST(c.[Proceeds_from_issuance_of_common_stock_other_equity] AS float),0) + ISNULL(CAST(c.[Proceeds_from_issuance_of_long_term_debt] AS float),0)) / NULLIF(CAST(i.[Total_operating_revenues] AS float),0) AS External_Financing_to_Revenue
FROM dbo.Cash_Flow c
JOIN dbo.Income_Statement i ON i.Ticker = c.Ticker AND i.[Fiscal_Year] = c.[Fiscal_Year]
ORDER BY c.Ticker, c.[Fiscal_Year];
