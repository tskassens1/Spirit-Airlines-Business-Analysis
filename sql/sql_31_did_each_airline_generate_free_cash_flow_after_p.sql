-- SQL-31: Did each airline generate free cash flow after paying for aircraft and equipment?
-- Section: Library C: cash flow statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Net_cash_provided_by_used_in_operating_activities] AS float) AS Operating_Cash_Flow_M,
       ABS(NULLIF(CAST([Purchase_of_property_and_equipment] AS float),0)) AS Capex_M,
       CAST([Net_cash_provided_by_used_in_operating_activities] AS float) - ABS(NULLIF(CAST([Purchase_of_property_and_equipment] AS float),0)) AS Free_Cash_Flow_M,          -- blank when capex isn't reported on this line
       CAST([Net_cash_provided_by_used_in_investing_activities] AS float) AS Net_Investing_Cash_Flow_M,
       CAST([Net_cash_provided_by_used_in_operating_activities] AS float) + CAST([Net_cash_provided_by_used_in_investing_activities] AS float) AS FCF_After_All_Investing_M,                -- complete for every airline-year
       CASE WHEN NULLIF(CAST([Purchase_of_property_and_equipment] AS float),0) IS NULL THEN 'Capex not reported on this line' ELSE '' END AS Capex_Note
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
