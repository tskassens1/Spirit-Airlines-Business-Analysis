-- SQL-55: Cancellation reasons by airline (chi-square data)
-- Section: Additional Python analyses
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT f.Ticker,
       YEAR(f.Flight_Date) AS Year,
       ISNULL(k.Description, f.Cancellation_Code) AS Reason,
       COUNT(*) AS Cancelled_Flights
FROM dbo.Flights f
LEFT JOIN dbo.Cancellation_Key k ON k.Code = f.Cancellation_Code
WHERE ISNULL(f.Cancelled,0) = 1
  AND NULLIF(LTRIM(RTRIM(f.Cancellation_Code)),'') IS NOT NULL
GROUP BY f.Ticker, YEAR(f.Flight_Date), ISNULL(k.Description, f.Cancellation_Code);
