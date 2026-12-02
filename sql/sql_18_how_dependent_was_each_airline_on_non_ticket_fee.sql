-- SQL-18: How dependent was each airline on non-ticket (fee) revenue versus passenger fares?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Passenger_revenue] AS float) AS Passenger_Revenue_M,
       CAST([Other_non_ticket_revenue] AS float) AS Non_Ticket_Revenue_M,
       CAST([Passenger_revenue] AS float) / NULLIF(CAST([Total_operating_revenues] AS float),0) AS Passenger_Share,
       CAST([Other_non_ticket_revenue] AS float) / NULLIF(CAST([Total_operating_revenues] AS float),0) AS Non_Ticket_Share,
       CASE WHEN CAST([Passenger_revenue] AS float) IS NULL AND CAST([Other_non_ticket_revenue] AS float) IS NULL THEN 'Not reported separately this year'
            ELSE '' END AS Reporting_Note
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
