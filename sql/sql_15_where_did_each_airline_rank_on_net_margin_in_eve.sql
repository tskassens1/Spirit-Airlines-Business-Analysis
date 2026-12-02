-- SQL-15: Where did each airline rank on net margin in every year?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH m AS (
    SELECT Ticker, [Fiscal_Year] AS Fiscal_Year, CAST([Net_income_loss] AS float) / NULLIF(CAST([Total_operating_revenues] AS float),0) AS Net_Margin
    FROM dbo.Income_Statement
)
SELECT Fiscal_Year, Ticker, Net_Margin,
       RANK() OVER (PARTITION BY Fiscal_Year ORDER BY Net_Margin DESC) AS Margin_Rank,
       Net_Margin - AVG(Net_Margin) OVER (PARTITION BY Fiscal_Year) AS Gap_vs_Peer_Avg
FROM m
ORDER BY Fiscal_Year, Margin_Rank;
