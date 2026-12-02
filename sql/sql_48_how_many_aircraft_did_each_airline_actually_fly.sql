-- SQL-48: How many aircraft did each airline actually fly each month, and how hard was each aircraft used?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker,
       DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1) AS Month_Start,
       COUNT(DISTINCT Tail_Num) AS Active_Aircraft,
       1.0 * COUNT(*) / NULLIF(COUNT(DISTINCT Tail_Num),0)
           / DAY(EOMONTH(MIN(Flight_Date))) AS Flights_per_Aircraft_per_Day
FROM dbo.Flights
WHERE ISNULL(Cancelled,0) = 0 AND NULLIF(LTRIM(RTRIM(Tail_Num)),'') IS NOT NULL
GROUP BY Ticker, DATEFROMPARTS(YEAR(Flight_Date), MONTH(Flight_Date), 1)
ORDER BY Ticker, Month_Start;
