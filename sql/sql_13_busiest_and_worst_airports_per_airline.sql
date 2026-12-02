-- SQL-13: Busiest and worst airports per airline
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker,
       Origin AS airport,
       COUNT(*) AS flights,
       1.0*SUM(CASE WHEN ISNULL(Cancelled,0)=1 THEN 1 ELSE 0 END) / COUNT(*) AS cancel_rate,
       1.0*SUM(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END)
           / NULLIF(SUM(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 THEN 1 ELSE 0 END),0) AS delay_rate,
       AVG(1.0*Departure_Delay) AS avg_dep_delay,
       AVG(1.0*Taxi_Out) AS avg_taxi_out
FROM dbo.Flights
GROUP BY Ticker, Origin;
