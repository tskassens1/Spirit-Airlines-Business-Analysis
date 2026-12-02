-- SQL-22: Did each airline have enough short-term assets to pay its short-term bills?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Total_current_assets] AS float) AS Current_Assets_M, CAST([Total_current_liabilities] AS float) AS Current_Liabilities_M,
       CAST([Total_current_assets] AS float) / NULLIF(CAST([Total_current_liabilities] AS float),0) AS Current_Ratio,
       (ISNULL(CAST([Cash_and_cash_equivalents] AS float),0) + ISNULL(CAST([Short_term_investment_securities] AS float),0)) / NULLIF(CAST([Total_current_liabilities] AS float),0) AS Cash_Ratio
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
