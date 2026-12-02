-- SQL-28: How efficiently did each airline use its assets (return on assets and asset turnover)?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT b.Ticker, b.[Fiscal_Year] AS Fiscal_Year,
       CAST(i.[Net_income_loss] AS float) / NULLIF(CAST(b.[Total_assets] AS float),0) AS Return_on_Assets,
       CAST(i.[Total_operating_revenues] AS float) / NULLIF(CAST(b.[Total_assets] AS float),0) AS Asset_Turnover
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.[Fiscal_Year] = b.[Fiscal_Year]
ORDER BY b.Ticker, b.[Fiscal_Year];
