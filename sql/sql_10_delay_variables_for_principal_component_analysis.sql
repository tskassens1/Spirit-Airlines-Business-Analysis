-- SQL-10: Delay variables for principal component analysis
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT
    Arrival_Delay,
    Departure_Delay,
    Taxi_Out
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Arrival_Delay IS NOT NULL
  AND Departure_Delay IS NOT NULL
  AND Taxi_Out IS NOT NULL
  AND CHECKSUM(Flight_Date, Flight_Num, Origin, CRS_Departure_Time, Airline_ID) % 70 = 0;
