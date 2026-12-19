# Seed records behind the main results

Each CSV selects rows and columns from the [SPoS archive, version 1.0.0](https://doi.org/10.5281/zenodo.25243072). The original column names, row order and numeric strings are preserved. The 920 rows describe matched runs across several suites. Some tests share inputs or replay controls, so the row count does not measure independent replication.

From the `scientific-reports` directory, run `python3 scripts/build_tables.py --check` to verify the eight main CSVs and print the S2 ablation and 128-shard workload contrasts. Omit `--check` to regenerate the tables. To check every extracted value and rebuilt table against the full release, use `python3 scripts/build_tables.py --check --archive /path/to/SPoS`, where the extracted directory contains `study/` and `results/`. All commands use the Python standard library and work offline. They aggregate existing simulations. The archived simulator is needed to generate new runs.

| File | Rows | Original file under `SPoS/study/` | Selection |
|---|---:|---|---|
| [integrated.csv](integrated.csv) | 340 | `integrated/study/seeds.csv` | Cells 1–6 for Tables 5 and 6A. Cells 7–10 and 26, 28, 30, 32 for Table 7. Cells 39, 41, 40 and 2 for the S2 stake transformation contrast. |
| [ownership.csv](ownership.csv) | 100 | `integrated/split/by_seed.csv` | Table 6B. Flat payments over 200 epochs. One, two and four unlinked keys or two and four keys with a shared tag. |
| [screening.csv](screening.csv) | 100 | `threshold/seeds.csv` | Table 8. S6, recovery on, five cutoffs. |
| [workload.csv](workload.csv) | 80 | `targeted/study/seeds.csv` | Table 9. Block 17, four rules, 128 validators and 1,024 offers per epoch. |
| [scaling.csv](scaling.csv) | 200 | `targeted/confirm/seeds.csv` | Table 10. Standard recharge, raw and full rules at 256 offers per shard. Includes another 40 rows for the 32-offer contrast at 128 shards. |
| [device.csv](device.csv) | 100 | `lightweight/runs.csv` | Table 11. Five combinations of selection rule and recovery at 1,024 offers per epoch. |

Each condition uses 20 matched seeds. The first three files use 4101–4120. The other three use 8101–8120, 9101–9120 and 12101–12120, respectively. Match by seed within each suite and condition. Run IDs restart across suites.

## Reading the results

- Table 5 sums certificate counts and payment slots. Each certificate requires three paid duties. The recovery residual counts unfilled committees. Complete runs are counted out of 20.
- Table 6A averages per-run inequality measures over all owners, including owners with zero shares. Majority counts refer to strictly more than half of seats. Table 6B shows the linked two- and four-key cases separately. Their identical means share a single row in print.
- Table 7 separates occupied keys from vote weight. “Sortition” is an Algorand-inspired comparator. Percentages for seats, votes and credits refer to the initially largest S2 owner. Completion refers to S6.
- Table 8 divides initial shortages by 8,000 shard-epochs per cutoff. Table 9 uses `raw` for untreated stake, `transform` for capping and compression, `score` for raw stake with fitness and waiting, and `full` for SPoS.
- Table 10 averages run rates in certificates per simulated tick. The printed workload contrasts use the geometric mean of the 20 paired rate ratios from integer certificate and tick counts. This can differ from dividing the two table means.
- Table 11 averages each run’s busiest-device work, its share of all work, and the simulated charge debit per certificate. A certificate accounts for four work units. Charge points do not measure handset energy.

The table builder reproduces the decimal precision of the archive. See the release for full event records, model execution instructions and interval calculations.
