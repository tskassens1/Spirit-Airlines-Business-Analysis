-- SQL-53: At Spirit's five busiest airports, what share of the four carriers' flights did each airline operate each year?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH top5 AS (
    SELECT TOP (5) Origin
    FROM dbo.Flights
    WHERE Ticker = 'SAVE'
    GROUP BY Origin
    ORDER BY COUNT(*) DESC
),
a AS (
    SELECT YEAR(f.Flight_Date) AS yr, f.Origin, f.Ticker, COUNT(*) AS Flights
    FROM dbo.Flights f
    JOIN top5 t ON t.Origin = f.Origin
    GROUP BY YEAR(f.Flight_Date), f.Origin, f.Ticker
)
SELECT Origin, yr AS Year, Ticker, Flights,
       1.0 * Flights / SUM(Flights) OVER (PARTITION BY yr, Origin) AS Share_of_4_Carriers
FROM a
ORDER BY Origin, yr, Share_of_4_Carriers DESC;
