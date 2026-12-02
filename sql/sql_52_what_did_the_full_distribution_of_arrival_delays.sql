-- SQL-52: What did the full distribution of arrival delays look like for each airline in 2024 (median, 75th, 90th, 99th percentile)?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT DISTINCT Ticker,
       PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS Median_Delay,
       PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS P75_Delay,
       PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS P90_Delay,
       PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY Arrival_Delay) OVER (PARTITION BY Ticker) AS P99_Delay
FROM dbo.Flights
WHERE Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
  AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay IS NOT NULL
ORDER BY Ticker;
