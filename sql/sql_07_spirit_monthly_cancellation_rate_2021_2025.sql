-- SQL-7: Spirit monthly cancellation rate, 2021-2025
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT
    YEAR(Flight_Date) AS Flight_Year,
    MONTH(Flight_Date) AS Flight_Month,
    COUNT(*) AS Total_Flights,
    SUM(CASE WHEN Cancelled = 1 THEN 1 ELSE 0 END)
        AS Cancelled_Flights,
    ROUND(
        100.0 * SUM(
            CASE WHEN Cancelled = 1 THEN 1 ELSE 0 END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS Cancellation_Rate
FROM dbo.Flights
WHERE Ticker = 'SAVE'
  AND Flight_Date >= '2021-01-01'
  AND Flight_Date < '2026-01-01'
GROUP BY
    YEAR(Flight_Date),
    MONTH(Flight_Date)
ORDER BY
    Flight_Year,
    Flight_Month;
