-- SQL-17: How large did each airline's cumulative profits or losses grow over the period?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year, CAST([Net_income_loss] AS float) AS Net_Income_M,
       SUM(CAST([Net_income_loss] AS float)) OVER (PARTITION BY Ticker ORDER BY [Fiscal_Year]
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS Cumulative_Net_Income_M
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
