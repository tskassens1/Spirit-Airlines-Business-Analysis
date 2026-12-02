-- SQL-45: What were Spirit's 10 busiest routes in 2024, and how punctual were they?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT TOP (10)
       f.Origin, f.Destination,
       o.Description AS Origin_Airport, d.Description AS Destination_Airport,
       COUNT(*) AS Flights,
       AVG(CASE WHEN ISNULL(f.Cancelled,0) = 0 AND ISNULL(f.Diverted,0) = 0
                THEN CASE WHEN f.Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
FROM dbo.Flights f
LEFT JOIN dbo.Airport_Key o ON o.Code = f.Origin
LEFT JOIN dbo.Airport_Key d ON d.Code = f.Destination
WHERE f.Ticker = 'SAVE' AND f.Flight_Date >= '2024-01-01' AND f.Flight_Date < '2025-01-01'
GROUP BY f.Origin, f.Destination, o.Description, d.Description
ORDER BY Flights DESC;
