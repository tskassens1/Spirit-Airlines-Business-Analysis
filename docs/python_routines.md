# Python routines (30)

All routines live in [`notebooks/Spirit_Notebook.ipynb`](../notebooks/Spirit_Notebook.ipynb), each under a heading
that starts with its number (for example `R13 · SQL-54 — ...`). The same code, in the same order, is in
[`src/spirit_analysis.py`](../src/spirit_analysis.py). Libraries: pandas, NumPy, SciPy, statsmodels, scikit-learn,
matplotlib and seaborn.

| # | Section | What it does | Charts | Saved output |
|---|---|---|---|---|
| R1 | Method 1 – Descriptive statistics | Builds the airline-year table (SQL-1) and joins revenue and profit | – | [text](../outputs/results/r1_sql_1_airline_year_table_flights_delays_and_cancellations_joined_to.txt) |
| R2 | Method 1 | Cancellation, delay and on-time rates; profit margins; revenue growth | – | [text](../outputs/results/r2_cancellation_delay_and_on_time_rates_profit_margins_revenue_growth.txt) |
| R3 | Method 1 | Spirit annual summary and describe() table | – | [text](../outputs/results/r3_spirit_annual_summary_and_describe_table.txt) |
| R4 | Method 1 | Airline-year summary and H1/H2 Pearson correlations | – | [text](../outputs/results/r4_airline_year_summary_and_h1_h2_pearson_correlations.txt) |
| R5 | Method 1 | Mean, median, SD, min, max and range table | – | [text](../outputs/results/r5_mean_median_sd_min_max_and_range_table.txt) |
| R6 | Method 2 – Data visualization | Spirit operational performance by year | [1](../outputs/charts/r6_chart_spirit_operational_performance_by_year_1.png) | – |
| R7 | Method 2 | Spirit net profit margin and operating revenue charts | [1](../outputs/charts/r7_charts_spirit_net_profit_margin_and_operating_revenue_1.png), [2](../outputs/charts/r7_charts_spirit_net_profit_margin_and_operating_revenue_2.png) | – |
| R8 | Method 2 | Spirit on-time rate vs. net profit margin | [1](../outputs/charts/r8_chart_spirit_on_time_rate_vs_net_profit_margin_1.png) | – |
| R9 | Method 2 | On-time arrival rate by airline and year | [1](../outputs/charts/r9_chart_on_time_arrival_rate_by_airline_and_year_1.png) | – |
| R10 | Method 2 | H1/H2 scatter plots with trend lines and Pearson r | [1](../outputs/charts/r10_h1_h2_scatter_plots_with_trend_lines_and_pearson_r_1.png), [2](../outputs/charts/r10_h1_h2_scatter_plots_with_trend_lines_and_pearson_r_2.png), [3](../outputs/charts/r10_h1_h2_scatter_plots_with_trend_lines_and_pearson_r_3.png), [4](../outputs/charts/r10_h1_h2_scatter_plots_with_trend_lines_and_pearson_r_4.png), [5](../outputs/charts/r10_h1_h2_scatter_plots_with_trend_lines_and_pearson_r_5.png) | – |
| R11 | Method 2 | Spirit arrival-delay histogram (SQL-2) | [1](../outputs/charts/r11_sql_2_spirit_arrival_delay_histogram_1.png) | [text](../outputs/results/r11_sql_2_spirit_arrival_delay_histogram.txt) |
| R12 | Method 3 – Correlation | Pooled, within-airline and within-airline-and-year correlations with Holm correction (SQL-3, SQL-4) | [1](../outputs/charts/r12_sql_3_sql_4_correlation_tests_pooled_within_airline_within_airline_1.png) | [text](../outputs/results/r12_sql_3_sql_4_correlation_tests_pooled_within_airline_within_airline.txt) |
| R13 | Method 4 – Multiple linear regression | Regression of Spirit arrival delay with HC3 robust errors and VIF (SQL-54) | – | [text](../outputs/results/r13_sql_54_multiple_linear_regression_of_spirit_arrival_delay.txt) |
| R14 | Method 4 | Diagnostics: residual plots, Q-Q plot, Breusch-Pagan test | [1](../outputs/charts/r14_regression_diagnostics_residual_plots_q_q_plot_breusch_pagan_test_1.png) | [text](../outputs/results/r14_regression_diagnostics_residual_plots_q_q_plot_breusch_pagan_test.txt) |
| R15 | Method 5 – Logistic regression | Late-or-cancelled model with odds ratios and ROC AUC (SQL-6) | [1](../outputs/charts/r15_sql_6_logistic_regression_late_or_cancelled_flights_1.png) | [text](../outputs/results/r15_sql_6_logistic_regression_late_or_cancelled_flights.txt) |
| R16 | Method 5 | Gradient boosting benchmark and permutation importance | [1](../outputs/charts/r16_gradient_boosting_vs_logistic_regression_1.png) | [text](../outputs/results/r16_gradient_boosting_vs_logistic_regression.txt) |
| R17 | Method 6 – Time series | Spirit monthly flights and cancellation-rate charts (SQL-7) | [1](../outputs/charts/r17_charts_spirit_monthly_flights_and_cancellation_rate_1.png) | [text](../outputs/results/r17_charts_spirit_monthly_flights_and_cancellation_rate.txt) |
| R18 | Method 6 | Seasonal decomposition and linear trend test | [1](../outputs/charts/r18_seasonal_decomposition_and_linear_trend_test_1.png) | [text](../outputs/results/r18_seasonal_decomposition_and_linear_trend_test.txt) |
| R19 | Method 7 – K-means clustering | Clusters 119 airports by delay profile (SQL-8) | – | [text](../outputs/results/r19_sql_8_k_means_clustering_of_airports.txt) |
| R20 | Method 8 – ANOVA | One-way ANOVA and Tukey HSD by airline (SQL-9) | – | [text](../outputs/results/r20_sql_9_one_way_anova_and_tukey_hsd.txt) |
| R21 | Method 8 | Kruskal-Wallis and Mann-Whitney U with effect sizes | – | [text](../outputs/results/r21_kruskal_wallis_and_mann_whitney_u_non_parametric_check.txt) |
| R22 | Method 8 | Chi-square: cancellation reason by airline (SQL-55) | [1](../outputs/charts/r22_sql_55_chi_square_cancellation_reason_airline_1.png) | [text](../outputs/results/r22_sql_55_chi_square_cancellation_reason_airline.txt) |
| R23 | Method 9 – PCA | Principal components of arrival delay, departure delay and taxi-out (SQL-10) | [1](../outputs/charts/r23_sql_10_principal_component_analysis_of_delay_variables_1.png) | [text](../outputs/results/r23_sql_10_principal_component_analysis_of_delay_variables.txt) |
| R24 | Method 10 – SQL aggregation | Seasonality by calendar month with charts (SQL-12) | [1](../outputs/charts/r24_sql_12_seasonality_by_calendar_month_with_charts_1.png) | [text](../outputs/results/r24_sql_12_seasonality_by_calendar_month_with_charts.txt) |
| R25 | Method 10 | Busiest and worst airports per airline (SQL-13) | – | [text](../outputs/results/r25_sql_13_busiest_and_worst_airports_per_airline.txt) |
| R26 | Additional analyses | Fixed-effects regression retest of H1/H2 | – | [text](../outputs/results/r26_regression_with_airline_and_year_fixed_effects_h1_h2_retest.txt) |
| R27 | Additional analyses | Spirit before vs. after the 2024 filing, difference-in-differences with Frontier (SQL-56) | [1](../outputs/charts/r27_sql_56_spirit_before_vs_after_the_bankruptcy_filing_compared_with_1.png) | [text](../outputs/results/r27_sql_56_spirit_before_vs_after_the_bankruptcy_filing_compared_with.txt) |
| R28 | Additional analyses | Delay propagation along each aircraft's day (SQL-57) | [1](../outputs/charts/r28_sql_57_delay_propagation_along_each_aircraft_s_day_1.png) | [text](../outputs/results/r28_sql_57_delay_propagation_along_each_aircraft_s_day.txt) |
| R29 | Financial charts | Altman Z''-score, current ratio, debt-to-assets and days of cash | [1](../outputs/charts/r29_financial_health_charts_altman_z_score_current_ratio_debt_to_asset_1.png) | [text](../outputs/results/r29_financial_health_charts_altman_z_score_current_ratio_debt_to_asset.txt) |
| R30 | Financial charts | Free cash flow and cost structure by airline | [1](../outputs/charts/r30_free_cash_flow_and_cost_structure_by_airline_1.png) | [text](../outputs/results/r30_free_cash_flow_and_cost_structure_by_airline.txt) |
