-- SQL-33: Was each airline borrowing more than it repaid (net new debt)?
-- Section: Library C: cash flow statement
-- Database: Spirit (Microsoft SQL Server 2022). Source: notebooks/Spirit_Notebook.ipynb
-- Analysis window: 2021-2025, applied here or in the Python code that runs the query.

SELECT Ticker, [Fiscal_Year] AS Fiscal_Year,
       ISNULL(CAST([Proceeds_from_issuance_of_long_term_debt] AS float),0) AS Debt_Issued_M,
       ABS(ISNULL(CAST([Payments_on_debt_and_capital_lease_obligations] AS float),0)) AS Debt_Repaid_M,
       ISNULL(CAST([Proceeds_from_issuance_of_long_term_debt] AS float),0) - ABS(ISNULL(CAST([Payments_on_debt_and_capital_lease_obligations] AS float),0)) AS Net_Borrowing_M,
       CAST([Net_cash_provided_by_used_in_financing_activities] AS float) AS Net_Financing_Cash_Flow_M
FROM dbo.Cash_Flow
ORDER BY Ticker, Fiscal_Year;
