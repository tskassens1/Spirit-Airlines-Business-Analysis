# data/

Raw data is **not** stored in this repository.

- Where each file came from and how it was prepared: [docs/data_sources_and_reproduction.md](../docs/data_sources_and_reproduction.md)
- Table and column definitions: [docs/data_dictionary.md](../docs/data_dictionary.md)

If you download the BTS files yourself, put them in `data/raw/`. That folder is listed in `.gitignore`, so the files
will never be committed by accident.

A small derived file that *is* included: [`outputs/airline_year_summary.csv`](../outputs/airline_year_summary.csv),
the 20 airline-year rows (4 airlines × 2021–2025) behind the main analysis.
