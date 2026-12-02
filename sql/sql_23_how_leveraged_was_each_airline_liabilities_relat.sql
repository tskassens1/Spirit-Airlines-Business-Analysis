-- SQL-23: How leveraged was each airline (liabilities relative to assets and equity)?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Total_assets] AS float) AS Total_Assets_M,
       CAST([Total_liabilities_and_shareholders_equity] AS float) - CAST([Total_shareholders_equity_deficit] AS float) AS Total_Liabilities_M,
       (CAST([Total_liabilities_and_shareholders_equity] AS float) - CAST([Total_shareholders_equity_deficit] AS float)) / NULLIF(CAST([Total_assets] AS float),0) AS Debt_to_Assets,
       (CAST([Total_liabilities_and_shareholders_equity] AS float) - CAST([Total_shareholders_equity_deficit] AS float)) / NULLIF(CAST([Total_shareholders_equity_deficit] AS float),0) AS Debt_to_Equity
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
