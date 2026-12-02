-- SQL-4: Revenue, net income and operating income per airline-year for the correlation tests
-- Section: Ten analytical methods
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker AS ticker, [Fiscal_Year] AS fiscal_year,
       [Total_operating_revenues]   AS revenue_m,            -- revenue (USD millions)
       [Net_income_loss]   AS net_income_m,         -- net income (USD millions)
       [Operating_income_loss] AS op_income_m           -- operating income (USD millions)
FROM dbo.Income_Statement;
