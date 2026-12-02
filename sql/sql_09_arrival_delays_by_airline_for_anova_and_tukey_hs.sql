-- SQL-9: Arrival delays by airline for ANOVA and Tukey HSD
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT
    Airline_ID,
    CAST(Arrival_Delay AS FLOAT) AS Arrival_Delay
FROM dbo.Flights
WHERE Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
  AND Cancelled = 0
  AND Diverted = 0
  AND Arrival_Delay IS NOT NULL
  AND Airline_ID IN ('AA', 'F9', 'G4', 'NK');
