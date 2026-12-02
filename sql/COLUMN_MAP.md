# Financial column map

The SQL library (SQL-14 to SQL-53) was written with short placeholders such as `{REV}`. In the notebook, the setup cell
looks up the real column names in `INFORMATION_SCHEMA.COLUMNS` and swaps them in before each query runs.
The `.sql` files in this folder already have the real names filled in, using this map.

Names marked * were cut short in the notebook's saved output, so they were rebuilt from the data dictionary with the
same naming rule the other 36 names follow (spaces and punctuation become `_`). Run `python src/run_sql.py --check`
against the database to confirm all of them.

| Placeholder | Table | Column |
|---|---|---|
| `FY` | All three | `Fiscal_Year` |
| `REV` | Income_Statement | `Total_operating_revenues` |
| `NI` | Income_Statement | `Net_income_loss` |
| `OPINC` | Income_Statement | `Operating_income_loss` |
| `OPEX` | Income_Statement | `Total_operating_expenses` |
| `FUEL` | Income_Statement | `Aircraft_fuel` |
| `LABOR` | Income_Statement | `Salaries_wages_and_benefits` |
| `MAINT` | Income_Statement | `Maintenance_materials_and_repairs` |
| `ARENT` | Income_Statement | `Aircraft_rent` |
| `LANDING` | Income_Statement | `Landing_fees_and_other_rents` |
| `DEPR` | Income_Statement | `Depreciation_and_amortization` |
| `PAXREV` | Income_Statement | `Passenger_revenue` |
| `OTHREV` | Income_Statement | `Other_non_ticket_revenue` |
| `INTEXP` | Income_Statement | `Interest_expense` |
| `IMPAIR` | Income_Statement | `Impairment_charges` |
| `RESTRUCT` | Income_Statement | `Restructuring_charges` |
| `REORG` | Income_Statement | `Reorganization_items_net` |
| `SPECIAL` | Income_Statement | `Special_charges_credits_other_custom_tagged_items_balancing` * |
| `TA` | Balance_Sheet | `Total_assets` |
| `TCA` | Balance_Sheet | `Total_current_assets` |
| `TCL` | Balance_Sheet | `Total_current_liabilities` |
| `CASH` | Balance_Sheet | `Cash_and_cash_equivalents` |
| `STI` | Balance_Sheet | `Short_term_investment_securities` |
| `LTD` | Balance_Sheet | `Long_term_debt_less_current_maturities_incl_finance_leases_from_2018` * |
| `CURMAT` | Balance_Sheet | `Current_maturities_of_long_term_debt_and_finance_leases` * |
| `OPLEASE_NC` | Balance_Sheet | `Operating_lease_liabilities_noncurrent` |
| `OPLEASE_C` | Balance_Sheet | `Current_operating_lease_liabilities` |
| `EQUITY` | Balance_Sheet | `Total_shareholders_equity_deficit` |
| `TLE` | Balance_Sheet | `Total_liabilities_and_shareholders_equity` |
| `RE` | Balance_Sheet | `Retained_earnings_accumulated_deficit` |
| `ATL` | Balance_Sheet | `Air_traffic_liability` |
| `LSC` | Balance_Sheet | `Liabilities_subject_to_compromise` |
| `OCF` | Cash_Flow | `Net_cash_provided_by_used_in_operating_activities` |
| `CAPEX` | Cash_Flow | `Purchase_of_property_and_equipment` |
| `FINCF` | Cash_Flow | `Net_cash_provided_by_used_in_financing_activities` |
| `INVCF` | Cash_Flow | `Net_cash_provided_by_used_in_investing_activities` |
| `DEBTIN` | Cash_Flow | `Proceeds_from_issuance_of_long_term_debt` |
| `DEBTOUT` | Cash_Flow | `Payments_on_debt_and_capital_lease_obligations` |
| `SLB` | Cash_Flow | `Proceeds_from_sale_leaseback_financing` |
| `EQIN` | Cash_Flow | `Proceeds_from_issuance_of_common_stock_other_equity` * |
| `NETCHG` | Cash_Flow | `Net_increase_decrease_in_cash_incl_restricted_cash_from_2019` * |
| `ENDCASH` | Cash_Flow | `Cash_at_end_of_period_incl_restricted_cash_from_2019` * |
| `NI_CF` | Cash_Flow | `Net_income_loss` |
