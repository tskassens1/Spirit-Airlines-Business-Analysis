-- SQL-43: What caused the delay minutes at each airline (carrier, weather, air traffic system, security, late aircraft)?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH d AS (
    SELECT Ticker,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float))       AS Carrier,
           SUM(CAST(ISNULL(Weather_Delay,0) AS float))       AS Weather,
           SUM(CAST(ISNULL(NAS_Delay,0) AS float))           AS NAS,
           SUM(CAST(ISNULL(Security_Delay,0) AS float))      AS Security,
           SUM(CAST(ISNULL(Late_Aircraft_Delay,0) AS float)) AS Late_Aircraft
    FROM dbo.Flights
    GROUP BY Ticker
)
SELECT Ticker,
       Carrier / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)       AS Carrier_Share,
       Weather / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)       AS Weather_Share,
       NAS / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)           AS NAS_Share,
       Security / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0)      AS Security_Share,
       Late_Aircraft / NULLIF(Carrier + Weather + NAS + Security + Late_Aircraft,0) AS Late_Aircraft_Share
FROM d
ORDER BY Ticker;
