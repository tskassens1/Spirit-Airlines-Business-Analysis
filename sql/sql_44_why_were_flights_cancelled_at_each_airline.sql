-- SQL-44: Why were flights cancelled at each airline?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT f.Ticker,
       ISNULL(k.Description, f.Cancellation_Code) AS Cancellation_Reason,
       COUNT(*) AS Cancelled_Flights,
       1.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY f.Ticker) AS Share_of_Airline_Cancellations
FROM dbo.Flights f
LEFT JOIN dbo.Cancellation_Key k ON k.Code = f.Cancellation_Code
WHERE ISNULL(f.Cancelled,0) = 1
GROUP BY f.Ticker, ISNULL(k.Description, f.Cancellation_Code)
ORDER BY f.Ticker, Cancelled_Flights DESC;
