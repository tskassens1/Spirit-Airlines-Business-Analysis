-- SQL-11: Operations joined to financials per airline-year
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS fiscal_year,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months_present,
           SUM(CASE WHEN ISNULL(Cancelled,0)=1 THEN 1 ELSE 0 END) AS cancelled_flights,
           SUM(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed_15,
           AVG(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 THEN 1.0*Arrival_Delay END) AS avg_arr_delay
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
)
SELECT a.Airline_Name,
       o.Ticker,
       o.fiscal_year,
       o.flights,
       1.0*o.cancelled_flights / o.flights AS cancel_rate,
       1.0*o.delayed_15 / NULLIF(o.flown,0) AS delay_rate,
       o.avg_arr_delay,
       i.Total_operating_revenues AS revenue_m,
       i.Net_income_loss AS net_income_m,
       i.Net_income_loss / NULLIF(i.Total_operating_revenues,0) AS net_margin
FROM ops o
JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.Fiscal_Year = o.fiscal_year
JOIN dbo.Airlines a ON a.Ticker = o.Ticker
WHERE o.months_present = 12
ORDER BY o.Ticker, o.fiscal_year;
