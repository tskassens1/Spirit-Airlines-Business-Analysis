-- SQL-19: How heavy was each airline's interest burden, and could operating income cover it?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       ABS(CAST([Interest_expense] AS float)) AS Interest_Expense_M,
       ABS(CAST([Interest_expense] AS float)) / NULLIF(CAST([Total_operating_revenues] AS float),0) AS Interest_to_Revenue,
       CAST([Operating_income_loss] AS float) / NULLIF(ABS(CAST([Interest_expense] AS float)),0) AS Interest_Coverage,
       CASE WHEN CAST([Operating_income_loss] AS float) IS NULL OR CAST([Interest_expense] AS float) IS NULL THEN 'Missing data'
            WHEN CAST([Operating_income_loss] AS float) / NULLIF(ABS(CAST([Interest_expense] AS float)),0) < 1 THEN 'Cannot cover interest'
            WHEN CAST([Operating_income_loss] AS float) / NULLIF(ABS(CAST([Interest_expense] AS float)),0) < 3 THEN 'Thin coverage'
            ELSE 'Comfortable' END AS Coverage_Flag
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
