-- SQL-16: What share of operating expenses went to fuel, labor, maintenance, aircraft rent and landing fees?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Total_operating_expenses] AS float) AS Operating_Expenses_M,
       CAST([Aircraft_fuel] AS float)   / NULLIF(CAST([Total_operating_expenses] AS float),0) AS Fuel_Share,
       CAST([Salaries_wages_and_benefits] AS float)  / NULLIF(CAST([Total_operating_expenses] AS float),0) AS Labor_Share,
       CAST([Maintenance_materials_and_repairs] AS float)  / NULLIF(CAST([Total_operating_expenses] AS float),0) AS Maintenance_Share,
       CAST([Aircraft_rent] AS float)  / NULLIF(CAST([Total_operating_expenses] AS float),0) AS Aircraft_Rent_Share,
       CAST([Landing_fees_and_other_rents] AS float)/ NULLIF(CAST([Total_operating_expenses] AS float),0) AS Landing_Fees_Share
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
