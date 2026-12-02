-- SQL-14: How did revenue, operating margin and net margin change each year, and how fast did revenue grow?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker,
       [Fiscal_Year] AS Fiscal_Year,
       CAST([Total_operating_revenues] AS float) AS Revenue_M,
       CAST([Net_income_loss] AS float) AS Net_Income_M,
       CAST([Operating_income_loss] AS float) / NULLIF(CAST([Total_operating_revenues] AS float),0) AS Operating_Margin,
       CAST([Net_income_loss] AS float) / NULLIF(CAST([Total_operating_revenues] AS float),0) AS Net_Margin,
       (CAST([Total_operating_revenues] AS float) - LAG(CAST([Total_operating_revenues] AS float)) OVER (PARTITION BY Ticker ORDER BY [Fiscal_Year]))
         / NULLIF(LAG(CAST([Total_operating_revenues] AS float)) OVER (PARTITION BY Ticker ORDER BY [Fiscal_Year]),0) AS Revenue_Growth
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
