-- SQL-21: Which expense lines grew the most from 2021 to 2025 for each airline?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

WITH lines AS (
    SELECT i.Ticker, [Fiscal_Year] AS Fiscal_Year, v.Expense_Line, v.Amount
    FROM dbo.Income_Statement i
    CROSS APPLY (VALUES ('Fuel', CAST([Aircraft_fuel] AS float)), ('Labor', CAST([Salaries_wages_and_benefits] AS float)), ('Maintenance', CAST([Maintenance_materials_and_repairs] AS float)),
                        ('Aircraft rent', CAST([Aircraft_rent] AS float)), ('Landing fees', CAST([Landing_fees_and_other_rents] AS float)),
                        ('Depreciation', CAST([Depreciation_and_amortization] AS float))) v(Expense_Line, Amount)
)
SELECT Ticker, Expense_Line,
       MAX(CASE WHEN Fiscal_Year = 2021 THEN Amount END) AS FY2021_M,
       MAX(CASE WHEN Fiscal_Year = 2025 THEN Amount END) AS FY2025_M,
       MAX(CASE WHEN Fiscal_Year = 2025 THEN Amount END)
         / NULLIF(MAX(CASE WHEN Fiscal_Year = 2021 THEN Amount END),0) - 1 AS Growth_2021_2025
FROM lines
GROUP BY Ticker, Expense_Line
ORDER BY Ticker, Growth_2021_2025 DESC;
