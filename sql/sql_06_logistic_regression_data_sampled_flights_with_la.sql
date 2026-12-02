-- SQL-6: Logistic regression data: sampled flights with late-or-cancelled flag and cost shares
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH s AS (                                         -- sample FIRST, then join (much faster)
    SELECT Ticker, Flight_Date, Cancelled, Arrival_Delay, CRS_Departure_Time, Origin, Distance
    FROM dbo.Flights
    WHERE ISNULL(Diverted, 0) = 0                   -- diverted flights have no Arrival_Delay
      AND (ISNULL(Cancelled, 0) = 1 OR Arrival_Delay IS NOT NULL)
      AND Flight_Date < '2026-01-01'                -- 2026 has no financials yet
      AND CHECKSUM(Flight_Date, Flight_Num, Origin, CRS_Departure_Time, Airline_ID) % 25 = 0   -- same flights every run
)
SELECT
    CASE WHEN ISNULL(s.Cancelled, 0) = 1 OR s.Arrival_Delay >= 15 THEN 1 ELSE 0 END AS late_or_cancelled,
    s.Ticker                                   AS airline,
    MONTH(s.Flight_Date)                       AS month,
    DATENAME(weekday, s.Flight_Date)           AS day_of_week,
    (s.CRS_Departure_Time / 100) % 24          AS sched_dep_hour,
    s.Origin                                   AS origin,
    CAST(s.Distance AS float)                  AS distance_miles,
    CAST(i.Operating_income_loss / NULLIF(i.Total_operating_revenues, 0) AS float)      AS operating_margin,
    CAST(i.Net_income_loss / NULLIF(i.Total_operating_revenues, 0) AS float)            AS net_margin,
    CAST(i.Salaries_wages_and_benefits / NULLIF(i.Total_operating_expenses, 0) AS float) AS labor_cost_share,
    CAST(i.Aircraft_fuel / NULLIF(i.Total_operating_expenses, 0) AS float)              AS fuel_cost_share,
    CAST(i.Maintenance_materials_and_repairs / NULLIF(i.Total_operating_expenses, 0) AS float) AS maintenance_cost_share
FROM s
JOIN dbo.Income_Statement i
  ON i.Ticker = s.Ticker AND i.Fiscal_Year = YEAR(s.Flight_Date);
