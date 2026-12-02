-- SQL-32: What was each airline's cumulative free cash flow and free-cash-flow margin?
-- Section: Library C: cash flow statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH f AS (
    SELECT c.Ticker, c.[Fiscal_Year] AS Fiscal_Year,
           CAST(c.[Net_cash_provided_by_used_in_operating_activities] AS float) - ABS(NULLIF(CAST(c.[Purchase_of_property_and_equipment] AS float),0)) AS FCF_M,
           CAST(c.[Net_cash_provided_by_used_in_operating_activities] AS float) + CAST(c.[Net_cash_provided_by_used_in_investing_activities] AS float) AS FCF_All_Investing_M,
           CAST(i.[Total_operating_revenues] AS float) AS Revenue_M
    FROM dbo.Cash_Flow c
    JOIN dbo.Income_Statement i ON i.Ticker = c.Ticker AND i.[Fiscal_Year] = c.[Fiscal_Year]
)
SELECT Ticker, Fiscal_Year, FCF_M, FCF_All_Investing_M,
       FCF_M / NULLIF(Revenue_M,0) AS FCF_Margin,
       FCF_All_Investing_M / NULLIF(Revenue_M,0) AS FCF_All_Investing_Margin,
       SUM(FCF_All_Investing_M) OVER (PARTITION BY Ticker ORDER BY Fiscal_Year
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS Cumulative_FCF_All_Investing_M
FROM f
ORDER BY Ticker, Fiscal_Year;
