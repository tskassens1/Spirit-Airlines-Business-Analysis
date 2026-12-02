-- SQL-2: Spirit flight-level arrival delays (histogram data)
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

DECLARE @Ticker varchar(10) = 'SAVE', @StartDate date = '2021-01-01', @EndDate date = '2026-01-01';

SELECT CAST(Arrival_Delay AS float) AS Arrival_Delay
    FROM dbo.Flights
    WHERE UPPER(LTRIM(RTRIM(Ticker))) = @Ticker
      AND Flight_Date >= @StartDate AND Flight_Date < @EndDate
      AND Cancelled = 0 AND Diverted = 0 AND Arrival_Delay IS NOT NULL;
