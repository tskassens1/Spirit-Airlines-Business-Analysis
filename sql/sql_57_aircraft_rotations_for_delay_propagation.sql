-- SQL-57: Aircraft rotations for delay propagation
-- Section: Additional Python analyses
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Tail_Num, Flight_Date, TRY_CONVERT(int, CRS_Departure_Time) AS Sched_Dep,
       CAST(Departure_Delay AS float) AS Departure_Delay,
       CAST(Arrival_Delay   AS float) AS Arrival_Delay
FROM dbo.Flights
WHERE Ticker = 'SAVE' AND Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
  AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
  AND Arrival_Delay IS NOT NULL AND Departure_Delay IS NOT NULL
  AND NULLIF(LTRIM(RTRIM(Tail_Num)),'') IS NOT NULL;
