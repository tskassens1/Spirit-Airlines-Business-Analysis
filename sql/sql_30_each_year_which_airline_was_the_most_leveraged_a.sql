-- SQL-30: Each year, which airline was the most leveraged, and how far was each from the peer average?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH d AS (
    SELECT Ticker, [Fiscal_Year] AS Fiscal_Year, (CAST([Total_liabilities_and_shareholders_equity] AS float) - CAST([Total_shareholders_equity_deficit] AS float)) / NULLIF(CAST([Total_assets] AS float),0) AS Debt_to_Assets
    FROM dbo.Balance_Sheet
)
SELECT Fiscal_Year, Ticker, Debt_to_Assets,
       DENSE_RANK() OVER (PARTITION BY Fiscal_Year ORDER BY Debt_to_Assets DESC) AS Leverage_Rank,
       Debt_to_Assets - AVG(Debt_to_Assets) OVER (PARTITION BY Fiscal_Year) AS Gap_vs_Peer_Avg
FROM d
ORDER BY Fiscal_Year, Leverage_Rank;
