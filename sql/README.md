# SQL scripts (57 queries)

Every analytical query from the project, one file each, in T-SQL for Microsoft SQL Server 2022.
Each file starts with a comment block naming the query, its section and the database it runs on.

**To run one:** open it in SSMS and execute, or use `python src/run_sql.py sql/<file>.sql` (see the main README).
Queries that the notebook ran with Python parameters now declare those values at the top (`DECLARE @StartDate ...`).
Financial column names come from [COLUMN_MAP.md](COLUMN_MAP.md).

SQL-1 to SQL-13 feed the ten analytical methods; SQL-14 to SQL-53 are the query library; SQL-54 to SQL-57 feed the
additional Python analyses (R13, R22, R27, R28). Saved results are in [`outputs/results/`](../outputs/results/).

## Ten analytical methods

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-1 | Airline-year panel: flights, delays and cancellations joined to revenue and profit | [sql_01_airline_year_panel_flights_delays_and_cancellati.sql](sql_01_airline_year_panel_flights_delays_and_cancellati.sql) | [result](../outputs/results/r1_sql_1_airline_year_table_flights_delays_and_cancellations_joined_to.txt) |
| SQL-2 | Spirit flight-level arrival delays (histogram data) | [sql_02_spirit_flight_level_arrival_delays_histogram_dat.sql](sql_02_spirit_flight_level_arrival_delays_histogram_dat.sql) | [result](../outputs/results/r11_sql_2_spirit_arrival_delay_histogram.txt) |
| SQL-3 | Operational rates per airline-year for the H1/H2 correlation tests | [sql_03_operational_rates_per_airline_year_for_the_h1_h2.sql](sql_03_operational_rates_per_airline_year_for_the_h1_h2.sql) | [result](../outputs/results/r12_sql_3_sql_4_correlation_tests_pooled_within_airline_within_airline.txt) |
| SQL-4 | Revenue, net income and operating income per airline-year for the correlation tests | [sql_04_revenue_net_income_and_operating_income_per_airl.sql](sql_04_revenue_net_income_and_operating_income_per_airl.sql) | [result](../outputs/results/r12_sql_3_sql_4_correlation_tests_pooled_within_airline_within_airline.txt) |
| SQL-5 | Regression data: 10,000 random flights across the four airlines | [sql_05_regression_data_10_000_random_flights_across_the.sql](sql_05_regression_data_10_000_random_flights_across_the.sql) | [result](../outputs/results/sql_5_method_4_data_load_10_000_random_flights_all_four_airlines.txt) |
| SQL-6 | Logistic regression data: sampled flights with late-or-cancelled flag and cost shares | [sql_06_logistic_regression_data_sampled_flights_with_la.sql](sql_06_logistic_regression_data_sampled_flights_with_la.sql) | [result](../outputs/results/r15_sql_6_logistic_regression_late_or_cancelled_flights.txt) |
| SQL-7 | Spirit monthly cancellation rate, 2021-2025 | [sql_07_spirit_monthly_cancellation_rate_2021_2025.sql](sql_07_spirit_monthly_cancellation_rate_2021_2025.sql) | [result](../outputs/results/sql_7_spirit_monthly_cancellation_rate_20212025.txt) |
| SQL-8 | Airport delay profiles for K-means clustering | [sql_08_airport_delay_profiles_for_k_means_clustering.sql](sql_08_airport_delay_profiles_for_k_means_clustering.sql) | [result](../outputs/results/r19_sql_8_k_means_clustering_of_airports.txt) |
| SQL-9 | Arrival delays by airline for ANOVA and Tukey HSD | [sql_09_arrival_delays_by_airline_for_anova_and_tukey_hs.sql](sql_09_arrival_delays_by_airline_for_anova_and_tukey_hs.sql) | [result](../outputs/results/r20_sql_9_one_way_anova_and_tukey_hsd.txt) |
| SQL-10 | Delay variables for principal component analysis | [sql_10_delay_variables_for_principal_component_analysis.sql](sql_10_delay_variables_for_principal_component_analysis.sql) | [result](../outputs/results/r23_sql_10_principal_component_analysis_of_delay_variables.txt) |
| SQL-11 | Operations joined to financials per airline-year | [sql_11_operations_joined_to_financials_per_airline_year.sql](sql_11_operations_joined_to_financials_per_airline_year.sql) | [result](../outputs/results/sql_11_operations_joined_to_financials_per_airline_year.txt) |
| SQL-12 | Seasonality by calendar month | [sql_12_seasonality_by_calendar_month.sql](sql_12_seasonality_by_calendar_month.sql) | [result](../outputs/results/r24_sql_12_seasonality_by_calendar_month_with_charts.txt) |
| SQL-13 | Busiest and worst airports per airline | [sql_13_busiest_and_worst_airports_per_airline.sql](sql_13_busiest_and_worst_airports_per_airline.sql) | [result](../outputs/results/r25_sql_13_busiest_and_worst_airports_per_airline.txt) |

## Library A: income statement

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-14 | How did revenue, operating margin and net margin change each year, and how fast did revenue grow? | [sql_14_how_did_revenue_operating_margin_and_net_margin.sql](sql_14_how_did_revenue_operating_margin_and_net_margin.sql) | [result](../outputs/results/sql_14_how_did_revenue_operating_margin_and_net_margin_change_each_yea.txt) |
| SQL-15 | Where did each airline rank on net margin in every year? | [sql_15_where_did_each_airline_rank_on_net_margin_in_eve.sql](sql_15_where_did_each_airline_rank_on_net_margin_in_eve.sql) | [result](../outputs/results/sql_15_where_did_each_airline_rank_on_net_margin_in_every_year.txt) |
| SQL-16 | What share of operating expenses went to fuel, labor, maintenance, aircraft rent and landing fees? | [sql_16_what_share_of_operating_expenses_went_to_fuel_la.sql](sql_16_what_share_of_operating_expenses_went_to_fuel_la.sql) | [result](../outputs/results/sql_16_what_share_of_operating_expenses_went_to_fuel_labor_maintenance.txt) |
| SQL-17 | How large did each airline's cumulative profits or losses grow over the period? | [sql_17_how_large_did_each_airline_s_cumulative_profits.sql](sql_17_how_large_did_each_airline_s_cumulative_profits.sql) | [result](../outputs/results/sql_17_how_large_did_each_airline_s_cumulative_profits_or_losses_grow.txt) |
| SQL-18 | How dependent was each airline on non-ticket (fee) revenue versus passenger fares? | [sql_18_how_dependent_was_each_airline_on_non_ticket_fee.sql](sql_18_how_dependent_was_each_airline_on_non_ticket_fee.sql) | [result](../outputs/results/sql_18_how_dependent_was_each_airline_on_non_ticket_fee_revenue_versus.txt) |
| SQL-19 | How heavy was each airline's interest burden, and could operating income cover it? | [sql_19_how_heavy_was_each_airline_s_interest_burden_and.sql](sql_19_how_heavy_was_each_airline_s_interest_burden_and.sql) | [result](../outputs/results/sql_19_how_heavy_was_each_airline_s_interest_burden_and_could_operatin.txt) |
| SQL-20 | How much of each year's result came from one-time charges (impairment, restructuring, reorganization, special items)? | [sql_20_how_much_of_each_year_s_result_came_from_one_tim.sql](sql_20_how_much_of_each_year_s_result_came_from_one_tim.sql) | [result](../outputs/results/sql_20_how_much_of_each_year_s_result_came_from_one_time_charges_impai.txt) |
| SQL-21 | Which expense lines grew the most from 2021 to 2025 for each airline? | [sql_21_which_expense_lines_grew_the_most_from_2021_to_2.sql](sql_21_which_expense_lines_grew_the_most_from_2021_to_2.sql) | [result](../outputs/results/sql_21_which_expense_lines_grew_the_most_from_2021_to_2025_for_each_ai.txt) |

## Library B: balance sheet

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-22 | Did each airline have enough short-term assets to pay its short-term bills? | [sql_22_did_each_airline_have_enough_short_term_assets_t.sql](sql_22_did_each_airline_have_enough_short_term_assets_t.sql) | [result](../outputs/results/sql_22_did_each_airline_have_enough_short_term_assets_to_pay_its_short.txt) |
| SQL-23 | How leveraged was each airline (liabilities relative to assets and equity)? | [sql_23_how_leveraged_was_each_airline_liabilities_relat.sql](sql_23_how_leveraged_was_each_airline_liabilities_relat.sql) | [result](../outputs/results/sql_23_how_leveraged_was_each_airline_liabilities_relative_to_assets_a.txt) |
| SQL-24 | How much total debt (including leases) did each airline carry compared with its revenue? | [sql_24_how_much_total_debt_including_leases_did_each_ai.sql](sql_24_how_much_total_debt_including_leases_did_each_ai.sql) | [result](../outputs/results/sql_24_how_much_total_debt_including_leases_did_each_airline_carry_com.txt) |
| SQL-25 | How did shareholders' equity change, and when did it turn negative? | [sql_25_how_did_shareholders_equity_change_and_when_did.sql](sql_25_how_did_shareholders_equity_change_and_when_did.sql) | [result](../outputs/results/sql_25_how_did_shareholders_equity_change_and_when_did_it_turn_negativ.txt) |
| SQL-26 | How many days could each airline keep operating on its cash and short-term investments? | [sql_26_how_many_days_could_each_airline_keep_operating.sql](sql_26_how_many_days_could_each_airline_keep_operating.sql) | [result](../outputs/results/sql_26_how_many_days_could_each_airline_keep_operating_on_its_cash_and.txt) |
| SQL-27 | How large were advance ticket sales (air traffic liability) relative to revenue? (a signal of future bookings) | [sql_27_how_large_were_advance_ticket_sales_air_traffic.sql](sql_27_how_large_were_advance_ticket_sales_air_traffic.sql) | [result](../outputs/results/sql_27_how_large_were_advance_ticket_sales_air_traffic_liability_relat.txt) |
| SQL-28 | How efficiently did each airline use its assets (return on assets and asset turnover)? | [sql_28_how_efficiently_did_each_airline_use_its_assets.sql](sql_28_how_efficiently_did_each_airline_use_its_assets.sql) | [result](../outputs/results/sql_28_how_efficiently_did_each_airline_use_its_assets_return_on_asset.txt) |
| SQL-29 | When do bankruptcy markers (liabilities subject to compromise, accumulated deficit) appear on the balance sheet? | [sql_29_when_do_bankruptcy_markers_liabilities_subject_t.sql](sql_29_when_do_bankruptcy_markers_liabilities_subject_t.sql) | [result](../outputs/results/sql_29_when_do_bankruptcy_markers_liabilities_subject_to_compromise_ac.txt) |
| SQL-30 | Each year, which airline was the most leveraged, and how far was each from the peer average? | [sql_30_each_year_which_airline_was_the_most_leveraged_a.sql](sql_30_each_year_which_airline_was_the_most_leveraged_a.sql) | [result](../outputs/results/sql_30_each_year_which_airline_was_the_most_leveraged_and_how_far_was.txt) |

## Library C: cash flow statement

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-31 | Did each airline generate free cash flow after paying for aircraft and equipment? | [sql_31_did_each_airline_generate_free_cash_flow_after_p.sql](sql_31_did_each_airline_generate_free_cash_flow_after_p.sql) | [result](../outputs/results/sql_31_did_each_airline_generate_free_cash_flow_after_paying_for_aircr.txt) |
| SQL-32 | What was each airline's cumulative free cash flow and free-cash-flow margin? | [sql_32_what_was_each_airline_s_cumulative_free_cash_flo.sql](sql_32_what_was_each_airline_s_cumulative_free_cash_flo.sql) | [result](../outputs/results/sql_32_what_was_each_airline_s_cumulative_free_cash_flow_and_free_cash.txt) |
| SQL-33 | Was each airline borrowing more than it repaid (net new debt)? | [sql_33_was_each_airline_borrowing_more_than_it_repaid_n.sql](sql_33_was_each_airline_borrowing_more_than_it_repaid_n.sql) | [result](../outputs/results/sql_33_was_each_airline_borrowing_more_than_it_repaid_net_new_debt.txt) |
| SQL-34 | How well did reported profit turn into actual cash (earnings quality)? | [sql_34_how_well_did_reported_profit_turn_into_actual_ca.sql](sql_34_how_well_did_reported_profit_turn_into_actual_ca.sql) | [result](../outputs/results/sql_34_how_well_did_reported_profit_turn_into_actual_cash_earnings_qua.txt) |
| SQL-35 | How did each airline's year-end cash balance change from one year to the next? | [sql_35_how_did_each_airline_s_year_end_cash_balance_cha.sql](sql_35_how_did_each_airline_s_year_end_cash_balance_cha.sql) | [result](../outputs/results/sql_35_how_did_each_airline_s_year_end_cash_balance_change_from_one_ye.txt) |
| SQL-36 | How much did each airline rely on 'distress financing' (sale-leasebacks, new stock, new debt) relative to revenue? | [sql_36_how_much_did_each_airline_rely_on_distress_finan.sql](sql_36_how_much_did_each_airline_rely_on_distress_finan.sql) | [result](../outputs/results/sql_36_how_much_did_each_airline_rely_on_distress_financing_sale_lease.txt) |

## Library D: operations joined to financials

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-37 | How much revenue, cost and profit did each airline earn per scheduled domestic flight? | [sql_37_how_much_revenue_cost_and_profit_did_each_airlin.sql](sql_37_how_much_revenue_cost_and_profit_did_each_airlin.sql) | [result](../outputs/results/sql_37_how_much_revenue_cost_and_profit_did_each_airline_earn_per_sche.txt) |
| SQL-38 | Roughly how much revenue was at risk from cancelled flights each year? | [sql_38_roughly_how_much_revenue_was_at_risk_from_cancel.sql](sql_38_roughly_how_much_revenue_was_at_risk_from_cancel.sql) | [result](../outputs/results/sql_38_roughly_how_much_revenue_was_at_risk_from_cancelled_flights_eac.txt) |
| SQL-39 | Did revenue grow faster or slower than flight volume each year? | [sql_39_did_revenue_grow_faster_or_slower_than_flight_vo.sql](sql_39_did_revenue_grow_faster_or_slower_than_flight_vo.sql) | [result](../outputs/results/sql_39_did_revenue_grow_faster_or_slower_than_flight_volume_each_year.txt) |
| SQL-40 | What was each airline's Altman Z''-score (bankruptcy risk) each year? | [sql_40_what_was_each_airline_s_altman_z_score_bankruptc.sql](sql_40_what_was_each_airline_s_altman_z_score_bankruptc.sql) | [result](../outputs/results/sql_40_what_was_each_airline_s_altman_z_score_bankruptcy_risk_each_yea.txt) |
| SQL-41 | Overall scorecard: how did each airline rank on punctuality, profitability and liquidity each year? | [sql_41_overall_scorecard_how_did_each_airline_rank_on_p.sql](sql_41_overall_scorecard_how_did_each_airline_rank_on_p.sql) | [result](../outputs/results/sql_41_overall_scorecard_how_did_each_airline_rank_on_punctuality_prof.txt) |
| SQL-42 | Did airlines that spent a larger share of costs on maintenance also have more airline-caused (carrier) delay? | [sql_42_did_airlines_that_spent_a_larger_share_of_costs.sql](sql_42_did_airlines_that_spent_a_larger_share_of_costs.sql) | [result](../outputs/results/sql_42_did_airlines_that_spent_a_larger_share_of_costs_on_maintenance.txt) |

## Library E: flight operations

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-43 | What caused the delay minutes at each airline (carrier, weather, air traffic system, security, late aircraft)? | [sql_43_what_caused_the_delay_minutes_at_each_airline_ca.sql](sql_43_what_caused_the_delay_minutes_at_each_airline_ca.sql) | [result](../outputs/results/sql_43_what_caused_the_delay_minutes_at_each_airline_carrier_weather_a.txt) |
| SQL-44 | Why were flights cancelled at each airline? | [sql_44_why_were_flights_cancelled_at_each_airline.sql](sql_44_why_were_flights_cancelled_at_each_airline.sql) | [result](../outputs/results/sql_44_why_were_flights_cancelled_at_each_airline.txt) |
| SQL-45 | What were Spirit's 10 busiest routes in 2024, and how punctual were they? | [sql_45_what_were_spirit_s_10_busiest_routes_in_2024_and.sql](sql_45_what_were_spirit_s_10_busiest_routes_in_2024_and.sql) | [result](../outputs/results/sql_45_what_were_spirit_s_10_busiest_routes_in_2024_and_how_punctual_w.txt) |
| SQL-46 | Which Spirit routes (1,000+ flights) had the worst delay rates over the whole period? | [sql_46_which_spirit_routes_1_000_flights_had_the_worst.sql](sql_46_which_spirit_routes_1_000_flights_had_the_worst.sql) | [result](../outputs/results/sql_46_which_spirit_routes_1_000_flights_had_the_worst_delay_rates_ove.txt) |
| SQL-47 | On routes where Spirit and Frontier competed head-to-head in 2024, who was more punctual? | [sql_47_on_routes_where_spirit_and_frontier_competed_hea.sql](sql_47_on_routes_where_spirit_and_frontier_competed_hea.sql) | [result](../outputs/results/sql_47_on_routes_where_spirit_and_frontier_competed_head_to_head_in_20.txt) |
| SQL-48 | How many aircraft did each airline actually fly each month, and how hard was each aircraft used? | [sql_48_how_many_aircraft_did_each_airline_actually_fly.sql](sql_48_how_many_aircraft_did_each_airline_actually_fly.sql) | [result](../outputs/results/sql_48_how_many_aircraft_did_each_airline_actually_fly_each_month_and.txt) |
| SQL-49 | For Spirit in 2024, how much more likely was a flight to be late if the same aircraft's previous flight that day was late? | [sql_49_for_spirit_in_2024_how_much_more_likely_was_a_fl.sql](sql_49_for_spirit_in_2024_how_much_more_likely_was_a_fl.sql) | [result](../outputs/results/sql_49_for_spirit_in_2024_how_much_more_likely_was_a_flight_to_be_late.txt) |
| SQL-50 | How did monthly flight volume trend for each airline (3-month moving average and change vs. same month last year)? | [sql_50_how_did_monthly_flight_volume_trend_for_each_air.sql](sql_50_how_did_monthly_flight_volume_trend_for_each_air.sql) | [result](../outputs/results/sql_50_how_did_monthly_flight_volume_trend_for_each_airline_3_month_mo.txt) |
| SQL-51 | At what times of day and days of the week were Spirit flights most likely to be delayed? | [sql_51_at_what_times_of_day_and_days_of_the_week_were_s.sql](sql_51_at_what_times_of_day_and_days_of_the_week_were_s.sql) | [result](../outputs/results/sql_51_at_what_times_of_day_and_days_of_the_week_were_spirit_flights_m.txt) |
| SQL-52 | What did the full distribution of arrival delays look like for each airline in 2024 (median, 75th, 90th, 99th percentile)? | [sql_52_what_did_the_full_distribution_of_arrival_delays.sql](sql_52_what_did_the_full_distribution_of_arrival_delays.sql) | [result](../outputs/results/sql_52_what_did_the_full_distribution_of_arrival_delays_look_like_for.txt) |
| SQL-53 | At Spirit's five busiest airports, what share of the four carriers' flights did each airline operate each year? | [sql_53_at_spirit_s_five_busiest_airports_what_share_of.sql](sql_53_at_spirit_s_five_busiest_airports_what_share_of.sql) | [result](../outputs/results/sql_53_at_spirit_s_five_busiest_airports_what_share_of_the_four_carrie.txt) |

## Additional Python analyses

| # | Question / purpose | File | Saved result |
|---|---|---|---|
| SQL-54 | Reproducible sample of 10,000 Spirit flights for the arrival-delay regression | [sql_54_reproducible_sample_of_10_000_spirit_flights_for.sql](sql_54_reproducible_sample_of_10_000_spirit_flights_for.sql) | [result](../outputs/results/r13_sql_54_multiple_linear_regression_of_spirit_arrival_delay.txt) |
| SQL-55 | Cancellation reasons by airline (chi-square data) | [sql_55_cancellation_reasons_by_airline_chi_square_data.sql](sql_55_cancellation_reasons_by_airline_chi_square_data.sql) | [result](../outputs/results/r22_sql_55_chi_square_cancellation_reason_airline.txt) |
| SQL-56 | Spirit vs Frontier daily rates around the November 2024 filing | [sql_56_spirit_vs_frontier_daily_rates_around_the_novemb.sql](sql_56_spirit_vs_frontier_daily_rates_around_the_novemb.sql) | [result](../outputs/results/r27_sql_56_spirit_before_vs_after_the_bankruptcy_filing_compared_with.txt) |
| SQL-57 | Aircraft rotations for delay propagation | [sql_57_aircraft_rotations_for_delay_propagation.sql](sql_57_aircraft_rotations_for_delay_propagation.sql) | [result](../outputs/results/r28_sql_57_delay_propagation_along_each_aircraft_s_day.txt) |
