-- SQL-8: Airport delay profiles for K-means clustering
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT
    Origin AS Airport,
    COUNT(*) AS Flights,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
        THEN CAST(Arrival_Delay AS FLOAT)
    END) AS Avg_Arrival_Delay,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
        THEN CAST(Departure_Delay AS FLOAT)
    END) AS Avg_Departure_Delay,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
        THEN CAST(Taxi_Out AS FLOAT)
    END) AS Avg_Taxi_Out,
    AVG(CAST(Cancelled AS FLOAT)) AS Cancellation_Rate,
    AVG(CASE
        WHEN Cancelled = 0 AND Diverted = 0
         AND Arrival_Delay IS NOT NULL
        THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END
    END) AS Delay_Rate
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Origin IS NOT NULL
GROUP BY Origin
HAVING COUNT(*) >= 5000;
