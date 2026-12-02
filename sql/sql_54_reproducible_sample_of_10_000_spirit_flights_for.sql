-- SQL-54: Reproducible sample of 10,000 Spirit flights for the arrival-delay regression
-- Section: Additional Python analyses
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT TOP (10000)
       CAST(Arrival_Delay   AS float) AS Arrival_Delay,
       CAST(Departure_Delay AS float) AS Departure_Delay,
       CAST(Distance        AS float) AS Distance,
       CAST(Taxi_Out        AS float) AS Taxi_Out
FROM dbo.Flights
WHERE Airline_ID = 'NK'
  AND Flight_Date >= '2021-01-01' AND Flight_Date < '2026-01-01'
  AND ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
  AND Arrival_Delay IS NOT NULL AND Departure_Delay IS NOT NULL
  AND Distance IS NOT NULL AND Taxi_Out IS NOT NULL
ORDER BY CHECKSUM(Flight_Date, Flight_Num, Origin, CRS_Departure_Time),
         Flight_Date, Flight_Num, Origin, Destination, CRS_Departure_Time;
