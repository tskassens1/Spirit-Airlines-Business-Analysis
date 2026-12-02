-- SQL-47: On routes where Spirit and Frontier competed head-to-head in 2024, who was more punctual?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH r AS (
    SELECT Ticker, Origin, Destination, COUNT(*) AS Flights,
           AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                    THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
    FROM dbo.Flights
    WHERE Ticker IN ('SAVE','ULCC') AND Flight_Date >= '2024-01-01' AND Flight_Date < '2025-01-01'
    GROUP BY Ticker, Origin, Destination
)
SELECT s.Origin, s.Destination,
       s.Flights AS Spirit_Flights, f.Flights AS Frontier_Flights,
       s.Delay_Rate AS Spirit_Delay_Rate, f.Delay_Rate AS Frontier_Delay_Rate,
       CASE WHEN s.Delay_Rate < f.Delay_Rate THEN 'Spirit'
            WHEN s.Delay_Rate > f.Delay_Rate THEN 'Frontier' ELSE 'Tie' END AS More_Punctual
FROM r s
JOIN r f ON f.Origin = s.Origin AND f.Destination = s.Destination AND f.Ticker = 'ULCC'
WHERE s.Ticker = 'SAVE' AND s.Flights >= 200 AND f.Flights >= 200
ORDER BY s.Flights + f.Flights DESC;
