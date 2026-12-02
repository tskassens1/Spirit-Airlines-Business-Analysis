-- SQL-49: For Spirit in 2024, how much more likely was a flight to be late if the same aircraft's previous flight that day was late?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH s AS (
    SELECT CASE WHEN Arrival_Delay >= 15 THEN 1 ELSE 0 END AS Late,
           LAG(CASE WHEN Arrival_Delay >= 15 THEN 1 ELSE 0 END)
               OVER (PARTITION BY Tail_Num, Flight_Date ORDER BY TRY_CONVERT(int, CRS_Departure_Time)) AS Prev_Late
    FROM dbo.Flights
    WHERE Ticker = 'SAVE' AND Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
      AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay IS NOT NULL
      AND NULLIF(LTRIM(RTRIM(Tail_Num)),'') IS NOT NULL
)
SELECT CASE WHEN Prev_Late = 1 THEN 'Previous flight late (15+ min)'
            ELSE 'Previous flight on time' END AS Previous_Flight,
       COUNT(*) AS Flights,
       AVG(1.0 * Late) AS Share_Late
FROM s
WHERE Prev_Late IS NOT NULL
GROUP BY Prev_Late
ORDER BY Prev_Late DESC;
