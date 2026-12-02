-- SQL-20: How much of each year's result came from one-time charges (impairment, restructuring, reorganization, special items)?
-- Section: Library A: income statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.
-- Column names marked * in sql/COLUMN_MAP.md were rebuilt from the data dictionary; run src/run_sql.py --check to confirm them.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year, CAST([Net_income_loss] AS float) AS Net_Income_M,
       ISNULL(CAST([Impairment_charges] AS float),0) AS Impairment_M,
       ISNULL(CAST([Restructuring_charges] AS float),0) AS Restructuring_M,
       ISNULL(CAST([Reorganization_items_net] AS float),0) AS Reorganization_M,
       ISNULL(CAST([Special_charges_credits_other_custom_tagged_items_balancing] AS float),0) AS Special_Items_M,
       ISNULL(CAST([Impairment_charges] AS float),0) + ISNULL(CAST([Restructuring_charges] AS float),0) + ISNULL(CAST([Reorganization_items_net] AS float),0) + ISNULL(CAST([Special_charges_credits_other_custom_tagged_items_balancing] AS float),0) AS Total_One_Time_M,
       CAST([Net_income_loss] AS float) + ISNULL(CAST([Impairment_charges] AS float),0) + ISNULL(CAST([Restructuring_charges] AS float),0) + ISNULL(CAST([Reorganization_items_net] AS float),0) + ISNULL(CAST([Special_charges_credits_other_custom_tagged_items_balancing] AS float),0) AS Net_Income_Excl_One_Time_M
FROM dbo.Income_Statement
ORDER BY Ticker, Fiscal_Year;
