-- SQL-38: Roughly how much revenue was at risk from cancelled flights each year?
-- Section: Library D: operations joined to financials
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
)
SELECT o.Ticker, o.yr AS Fiscal_Year, o.cancelled AS Cancelled_Flights,
       1.0 * o.cancelled / NULLIF(o.flights,0) AS Cancellation_Rate,
       o.cancelled * (CAST(i.[Total_operating_revenues] AS float) * 1e6 / NULLIF(o.flights,0)) / 1e6 AS Est_Revenue_at_Risk_M,
       (o.cancelled * (CAST(i.[Total_operating_revenues] AS float) * 1e6 / NULLIF(o.flights,0)) / 1e6) / NULLIF(ABS(CAST(i.[Net_income_loss] AS float)),0) AS At_Risk_vs_Abs_Net_Income
FROM ops o
JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.[Fiscal_Year] = o.yr
WHERE o.months = 12
ORDER BY o.Ticker, o.yr;
