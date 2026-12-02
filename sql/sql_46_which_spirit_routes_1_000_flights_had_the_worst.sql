-- SQL-46: Which Spirit routes (1,000+ flights) had the worst delay rates over the whole period?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT TOP (10)
       Origin, Destination, COUNT(*) AS Flights,
       AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate,
       AVG(CAST(ISNULL(Cancelled,0) AS float)) AS Cancellation_Rate
FROM dbo.Flights
WHERE Ticker = 'SAVE'
GROUP BY Origin, Destination
HAVING COUNT(*) >= 1000
ORDER BY Delay_Rate DESC;
