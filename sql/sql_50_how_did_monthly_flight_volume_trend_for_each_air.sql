-- SQL-50: How did monthly flight volume trend for each airline (3-month moving average and change vs. same month last year)?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH m AS (
    SELECT Ticker, DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1) AS Month_Start, COUNT(*) AS Flights
    FROM dbo.Flights
    GROUP BY Ticker, DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1)
)
SELECT Ticker, Month_Start, Flights,
       AVG(1.0 * Flights) OVER (PARTITION BY Ticker ORDER BY Month_Start
                                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Moving_Avg_3M,
       1.0 * Flights / NULLIF(LAG(Flights, 12) OVER (PARTITION BY Ticker ORDER BY Month_Start),0) - 1 AS YoY_Change
FROM m
ORDER BY Ticker, Month_Start;
