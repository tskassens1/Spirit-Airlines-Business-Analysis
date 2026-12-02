-- SQL-26: How many days could each airline keep operating on its cash and short-term investments?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT b.Ticker, b.[Fiscal_Year] AS Fiscal_Year,
       ISNULL(CAST(b.[Cash_and_cash_equivalents] AS float),0) + ISNULL(CAST(b.[Short_term_investment_securities] AS float),0) AS Liquidity_M,
       CAST(i.[Total_operating_expenses] AS float) / 365.0 AS Daily_Operating_Cost_M,
       (ISNULL(CAST(b.[Cash_and_cash_equivalents] AS float),0) + ISNULL(CAST(b.[Short_term_investment_securities] AS float),0)) / NULLIF(CAST(i.[Total_operating_expenses] AS float) / 365.0, 0) AS Days_Cash_on_Hand
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.[Fiscal_Year] = b.[Fiscal_Year]
ORDER BY b.Ticker, b.[Fiscal_Year];
