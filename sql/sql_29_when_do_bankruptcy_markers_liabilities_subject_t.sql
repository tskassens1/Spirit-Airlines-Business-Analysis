-- SQL-29: When do bankruptcy markers (liabilities subject to compromise, accumulated deficit) appear on the balance sheet?
-- Section: Library B: balance sheet
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       CAST([Retained_earnings_accumulated_deficit] AS float) AS Retained_Earnings_M,
       ISNULL(CAST([Liabilities_subject_to_compromise] AS float),0) AS Liabilities_Subject_to_Compromise_M,
       CASE WHEN ISNULL(CAST([Liabilities_subject_to_compromise] AS float),0) > 0 THEN 'In Chapter 11' ELSE '' END AS Bankruptcy_Flag,
       CASE WHEN CAST([Retained_earnings_accumulated_deficit] AS float) < 0 THEN 'Accumulated deficit' ELSE '' END AS Deficit_Flag
FROM dbo.Balance_Sheet
ORDER BY Ticker, Fiscal_Year;
