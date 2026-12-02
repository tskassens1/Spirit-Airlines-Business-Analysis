-- SQL-39: Did revenue grow faster or slower than flight volume each year?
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
),
j AS (
    SELECT o.Ticker, o.yr, o.flights, CAST(i.[Total_operating_revenues] AS float) AS Revenue_M
    FROM ops o
    JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.[Fiscal_Year] = o.yr
    WHERE o.months = 12
)
SELECT Ticker, yr AS Fiscal_Year, flights, Revenue_M,
       1.0 * flights / NULLIF(LAG(flights) OVER (PARTITION BY Ticker ORDER BY yr),0) - 1 AS Flight_Growth,
       Revenue_M / NULLIF(LAG(Revenue_M) OVER (PARTITION BY Ticker ORDER BY yr),0) - 1 AS Revenue_Growth
FROM j
ORDER BY Ticker, yr;
