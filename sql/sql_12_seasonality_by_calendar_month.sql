-- SQL-12: Seasonality by calendar month
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH m AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           MONTH(Flight_Date) AS mo,
           COUNT(*) AS flights,
           SUM(CASE WHEN ISNULL(Cancelled,0)=1 THEN 1 ELSE 0 END) AS cancelled_flights,
           SUM(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0)=0 AND ISNULL(Diverted,0)=0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed_15
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date), MONTH(Flight_Date)
)
SELECT m.Ticker, m.yr, m.mo, m.flights,
       1.0*m.cancelled_flights / m.flights AS cancel_rate,
       1.0*m.delayed_15 / NULLIF(m.flown,0) AS delay_rate,
       i.Net_income_loss / NULLIF(i.Total_operating_revenues,0) AS annual_net_margin
FROM m
LEFT JOIN dbo.Income_Statement i ON i.Ticker = m.Ticker AND i.Fiscal_Year = m.yr
ORDER BY m.Ticker, m.yr, m.mo;
