-- SQL-25: How did shareholders' equity change, and when did it turn negative?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year, CAST([Total_shareholders_equity_deficit] AS float) AS Equity_M,
       CAST([Total_shareholders_equity_deficit] AS float) - LAG(CAST([Total_shareholders_equity_deficit] AS float)) OVER (PARTITION BY Ticker ORDER BY [Fiscal_Year]) AS Change_in_Equity_M,
       CASE WHEN CAST([Total_shareholders_equity_deficit] AS float) IS NULL THEN 'Missing data'
            WHEN CAST([Total_shareholders_equity_deficit] AS float) < 0 THEN 'Negative equity' ELSE 'Positive' END AS Equity_Status
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
