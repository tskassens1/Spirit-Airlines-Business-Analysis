-- SQL-1: Airline-year panel: flights, delays and cancellations joined to revenue and profit
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

DECLARE @StartDate date = '2021-01-01', @EndDate date = '2026-01-01', @StartYear int = 2021, @EndYear int = 2025;

WITH FlightsByYear AS (
 SELECT UPPER(LTRIM(RTRIM(Ticker))) AS Ticker,
        YEAR(Flight_Date) AS [Year],
        COUNT(*) AS Total_Flights,
        SUM(CASE WHEN Cancelled = 1 THEN 1 ELSE 0 END) AS Cancelled_Flights,
        SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND Arrival_Delay IS NOT NULL THEN 1 ELSE 0 END) AS Eligible_Arrivals,
        SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND Arrival_Delay < 15 THEN 1 ELSE 0 END) AS On_Time_Arrivals,
        SUM(CASE WHEN Cancelled = 0 AND Diverted = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS Delayed_Arrivals,
        AVG(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Arrival_Delay AS float) END) AS Avg_Arrival_Delay,
        STDEV(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Arrival_Delay AS float) END) AS SD_Arrival_Delay,
        MAX(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Arrival_Delay AS float) END) AS Max_Arrival_Delay,
        AVG(CASE WHEN Cancelled = 0 THEN CAST(Departure_Delay AS float) END) AS Avg_Departure_Delay,
        AVG(CASE WHEN Cancelled = 0 THEN CAST(Distance AS float) END) AS Avg_Distance_Miles,
        AVG(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Carrier_Delay AS float) END) AS Avg_Carrier_Delay,
        AVG(CASE WHEN Cancelled = 0 AND Diverted = 0 THEN CAST(Weather_Delay AS float) END) AS Avg_Weather_Delay
 FROM dbo.Flights
 WHERE Flight_Date >= @StartDate AND Flight_Date < @EndDate
   AND NULLIF(LTRIM(RTRIM(Ticker)), '') IS NOT NULL
 GROUP BY UPPER(LTRIM(RTRIM(Ticker))), YEAR(Flight_Date)
), FinancialByYear AS (
 SELECT UPPER(LTRIM(RTRIM(Ticker))) AS Ticker,
        [Fiscal_Year] AS [Year],
        CAST([Total_operating_revenues] AS float) AS Revenue_Millions,
        CAST([Net_income_loss] AS float) AS Net_Income_Millions,
        CAST([Operating_income_loss] AS float) AS Operating_Income_Millions,
        CAST([Total_operating_expenses] AS float) AS Operating_Expenses_Millions
 FROM dbo.Income_Statement
 WHERE [Fiscal_Year] BETWEEN @StartYear AND @EndYear
)
SELECT f.*, y.Revenue_Millions, y.Net_Income_Millions,
       y.Operating_Income_Millions, y.Operating_Expenses_Millions
FROM FlightsByYear f
LEFT JOIN FinancialByYear y
 ON f.Ticker = y.Ticker AND f.[Year] = y.[Year]
ORDER BY f.Ticker, f.[Year];
