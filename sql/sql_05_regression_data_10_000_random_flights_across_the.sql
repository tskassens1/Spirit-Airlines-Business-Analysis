-- SQL-5: Regression data: 10,000 random flights across the four airlines
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT TOP (10000)
    Airline_ID,
    CAST(Arrival_Delay AS FLOAT) AS Arrival_Delay,
    CAST(Distance AS FLOAT) AS Distance,
    CAST(Taxi_Out AS FLOAT) AS Taxi_Out,
    DATEPART(QUARTER, Flight_Date) AS Flight_Quarter,
    FLOOR(
        TRY_CONVERT(INT, CRS_Departure_Time) / 100.0
    ) AS Departure_Hour
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Airline_ID IN ('AA', 'F9', 'G4', 'NK')
  AND Cancelled = 0
  AND Diverted = 0
  AND Arrival_Delay IS NOT NULL
  AND Distance IS NOT NULL
  AND Taxi_Out IS NOT NULL
  AND TRY_CONVERT(INT, CRS_Departure_Time)
      BETWEEN 0 AND 2359
ORDER BY NEWID();
