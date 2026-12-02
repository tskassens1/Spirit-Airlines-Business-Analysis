-- SQL-40: What was each airline's Altman Z''-score (bankruptcy risk) each year?
-- Section: Library D: operations joined to financials
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH z AS (
    SELECT b.Ticker, b.[Fiscal_Year] AS Fiscal_Year,
           (CAST(b.[Total_current_assets] AS float) - CAST(b.[Total_current_liabilities] AS float)) / NULLIF(CAST(b.[Total_assets] AS float),0) AS X1_Working_Capital,
           CAST(b.[Retained_earnings_accumulated_deficit] AS float) / NULLIF(CAST(b.[Total_assets] AS float),0) AS X2_Retained_Earnings,
           CAST(i.[Operating_income_loss] AS float) / NULLIF(CAST(b.[Total_assets] AS float),0) AS X3_EBIT,
           CAST(b.[Total_shareholders_equity_deficit] AS float) / NULLIF(CAST(b.[Total_liabilities_and_shareholders_equity] AS float) - CAST(b.[Total_shareholders_equity_deficit] AS float),0) AS X4_Equity_to_Liabilities
    FROM dbo.Balance_Sheet b
    JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.[Fiscal_Year] = b.[Fiscal_Year]
)
SELECT z.*, s.Z_Score,
       CASE WHEN s.Z_Score IS NULL THEN 'Missing data'
            WHEN s.Z_Score > 2.6 THEN 'Safe'
            WHEN s.Z_Score >= 1.1 THEN 'Grey zone'
            ELSE 'Distress' END AS Risk_Zone
FROM z
CROSS APPLY (SELECT 6.56 * z.X1_Working_Capital + 3.26 * z.X2_Retained_Earnings
                    + 6.72 * z.X3_EBIT + 1.05 * z.X4_Equity_to_Liabilities AS Z_Score) s
ORDER BY z.Ticker, z.Fiscal_Year;
