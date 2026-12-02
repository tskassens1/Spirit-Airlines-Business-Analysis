-- SQL-51: At what times of day and days of the week were Spirit flights most likely to be delayed?
-- Section: Library E: flight operations
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT DATENAME(weekday, Flight_Date) AS Day_of_Week,
       DATEPART(weekday, Flight_Date) AS Day_Num,
       CASE WHEN CRS_Departure_Time < 900  THEN '1. Before 9 AM'
            WHEN CRS_Departure_Time < 1300 THEN '2. 9 AM - 1 PM'
            WHEN CRS_Departure_Time < 1700 THEN '3. 1 PM - 5 PM'
            WHEN CRS_Departure_Time < 2100 THEN '4. 5 PM - 9 PM'
            ELSE '5. After 9 PM' END AS Departure_Window,
       COUNT(*) AS Flights,
       AVG(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0
                THEN CASE WHEN Arrival_Delay >= 15 THEN 1.0 ELSE 0.0 END END) AS Delay_Rate
FROM dbo.Flights
WHERE Ticker = 'SAVE'
GROUP BY DATENAME(weekday, Flight_Date), DATEPART(weekday, Flight_Date),
         CASE WHEN CRS_Departure_Time < 900  THEN '1. Before 9 AM'
              WHEN CRS_Departure_Time < 1300 THEN '2. 9 AM - 1 PM'
              WHEN CRS_Departure_Time < 1700 THEN '3. 1 PM - 5 PM'
              WHEN CRS_Departure_Time < 2100 THEN '4. 5 PM - 9 PM'
              ELSE '5. After 9 PM' END
ORDER BY Day_Num, Departure_Window;
