-- SQL-3: Operational rates per airline-year for the H1/H2 correlation tests
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH f AS (
    SELECT Ticker                       AS ticker,        -- airline stock ticker (AAL, ALGT, SAVE, ULCC)
           Flight_Date                  AS fl_date,       -- date of the flight
           ISNULL(Cancelled, 0)         AS cancelled,     -- 1 = cancelled (blank counts as not cancelled)
           ISNULL(Diverted, 0)          AS diverted,      -- 1 = diverted to another airport
           Arrival_Delay                AS arr_delay      -- minutes late at arrival (negative = early)
    FROM dbo.Flights
)
SELECT ticker, YEAR(fl_date) AS fiscal_year,
       COUNT(*)                                                                             AS flights,            -- all scheduled flights
       COUNT(DISTINCT MONTH(fl_date))                                                       AS months_present,     -- how many months of data we have that year
       SUM(CASE WHEN cancelled = 1 THEN 1 ELSE 0 END)                                       AS cancelled_flights,  -- flights cancelled
       SUM(CASE WHEN cancelled = 0 AND diverted = 0 THEN 1 ELSE 0 END)                      AS flown,              -- flights that actually arrived as planned
       SUM(CASE WHEN cancelled = 0 AND diverted = 0 AND arr_delay >= 15 THEN 1 ELSE 0 END)  AS delayed_15,         -- arrived 15+ min late
       SUM(CASE WHEN cancelled = 0 AND diverted = 0 AND arr_delay <  15 THEN 1 ELSE 0 END)  AS ontime              -- arrived less than 15 min late
FROM f
WHERE fl_date IS NOT NULL
GROUP BY ticker, YEAR(fl_date);
