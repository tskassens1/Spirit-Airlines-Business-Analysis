-- SQL-27: How large were advance ticket sales (air traffic liability) relative to revenue? (a signal of future bookings)
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT b.Ticker, b.[Fiscal_Year] AS Fiscal_Year,
       CAST(b.[Air_traffic_liability] AS float) AS Air_Traffic_Liability_M,
       CAST(b.[Air_traffic_liability] AS float) / NULLIF(CAST(i.[Total_operating_revenues] AS float),0) AS ATL_to_Revenue,
       CAST(b.[Air_traffic_liability] AS float) / NULLIF(CAST(i.[Total_operating_revenues] AS float) / 365.0, 0) AS Days_of_Revenue_Booked_Ahead
FROM dbo.Balance_Sheet b
JOIN dbo.Income_Statement i ON i.Ticker = b.Ticker AND i.[Fiscal_Year] = b.[Fiscal_Year]
ORDER BY b.Ticker, b.[Fiscal_Year];
