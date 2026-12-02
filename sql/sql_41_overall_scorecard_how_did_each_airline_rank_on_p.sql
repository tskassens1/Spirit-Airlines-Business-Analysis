-- SQL-41: Overall scorecard: how did each airline rank on punctuality, profitability and liquidity each year?
-- Section: Library D: operations joined to financials
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH ops AS (
    SELECT Ticker,
           YEAR(Flight_Date) AS yr,
           COUNT(*) AS flights,
           COUNT(DISTINCT MONTH(Flight_Date)) AS months,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 1 THEN 1 ELSE 0 END) AS cancelled,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 THEN 1 ELSE 0 END) AS flown,
           SUM(CASE WHEN ISNULL(Cancelled,0) = 0 AND ISNULL(Diverted,0) = 0 AND Arrival_Delay >= 15 THEN 1 ELSE 0 END) AS delayed15,
           SUM(CAST(ISNULL(Carrier_Delay,0) AS float)) AS carrier_delay_min
    FROM dbo.Flights
    GROUP BY Ticker, YEAR(Flight_Date)
),
j AS (
    SELECT o.Ticker, o.yr,
           1 - 1.0 * o.delayed15 / NULLIF(o.flown,0) AS On_Time_Rate,
           CAST(i.[Net_income_loss] AS float) / NULLIF(CAST(i.[Total_operating_revenues] AS float),0) AS Net_Margin,
           CAST(b.[Total_current_assets] AS float) / NULLIF(CAST(b.[Total_current_liabilities] AS float),0) AS Current_Ratio
    FROM ops o
    JOIN dbo.Income_Statement i ON i.Ticker = o.Ticker AND i.[Fiscal_Year] = o.yr
    JOIN dbo.Balance_Sheet  b ON b.Ticker = o.Ticker AND b.[Fiscal_Year] = o.yr
    WHERE o.months = 12
),
r AS (
    SELECT *,
           RANK() OVER (PARTITION BY yr ORDER BY On_Time_Rate DESC) AS Rank_On_Time,
           RANK() OVER (PARTITION BY yr ORDER BY Net_Margin DESC)   AS Rank_Margin,
           RANK() OVER (PARTITION BY yr ORDER BY Current_Ratio DESC) AS Rank_Liquidity
    FROM j
)
SELECT yr AS Fiscal_Year, Ticker, On_Time_Rate, Net_Margin, Current_Ratio,
       Rank_On_Time, Rank_Margin, Rank_Liquidity,
       (Rank_On_Time + Rank_Margin + Rank_Liquidity) / 3.0 AS Average_Rank
FROM r
ORDER BY Fiscal_Year, Average_Rank;
