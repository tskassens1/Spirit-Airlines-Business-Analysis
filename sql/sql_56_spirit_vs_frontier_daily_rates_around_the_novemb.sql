-- SQL-56: Spirit vs Frontier daily rates around the November 2024 filing
-- Section: Additional Python analyses
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

-- Window: 270 days either side of Spirit's 2024-11-18 Chapter 11 filing
DECLARE @StartDate date = '2024-02-22', @EndDate date = '2025-08-15';

-- SQL-56
SELECT Ticker, Flight_Date,
       COUNT(*) AS Flights,
       AVG(CAST(ISNULL(Cancelled,0) AS float)) AS Cancel_Rate,
       AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
FROM dbo.Flights
WHERE Ticker IN ('SAVE','ULCC') AND Flight_Date >= @StartDate AND Flight_Date < @EndDate
GROUP BY Ticker, Flight_Date;
