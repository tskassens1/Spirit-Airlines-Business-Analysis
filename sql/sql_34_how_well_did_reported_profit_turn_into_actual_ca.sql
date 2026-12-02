-- SQL-34: How well did reported profit turn into actual cash (earnings quality)?
-- Section: Library C: cash flow statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Net_income_loss] AS float) AS Net_Income_M, CAST([Net_cash_provided_by_used_in_operating_activities] AS float) AS Operating_Cash_Flow_M,
       CAST([Net_cash_provided_by_used_in_operating_activities] AS float) - CAST([Net_income_loss] AS float) AS Cash_Minus_Profit_M,
       CASE WHEN CAST([Net_cash_provided_by_used_in_operating_activities] AS float) IS NULL OR CAST([Net_income_loss] AS float) IS NULL THEN 'Missing data'
            WHEN CAST([Net_cash_provided_by_used_in_operating_activities] AS float) < 0 AND CAST([Net_income_loss] AS float) < 0 THEN 'Losing money and burning cash'
            WHEN CAST([Net_cash_provided_by_used_in_operating_activities] AS float) < 0 THEN 'Burning cash'
            WHEN CAST([Net_income_loss] AS float) < 0 THEN 'Accounting loss, cash positive'
            ELSE 'Profitable and cash positive' END AS Cash_Profile
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
