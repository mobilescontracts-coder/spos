# SPoS for mobile smart contract validation

**Scientific Reports revision** · [Open the CPN model](model/SPoS_Issuance.cpn) · [Browse the figures](figures/README.md) · [Download the full study](https://doi.org/10.5281/zenodo.25243072)

This folder contains one executable Colored Petri Net, the figures and the data behind the revised study. The model follows validator balances and device state across epochs. The analysis uses 20 matched seeds per condition. The main experiments cover 100 epochs, with 200 epochs for selected ownership and reward comparisons.

[![SPoS hierarchy, from initialisation through election, shard processing and epoch accounting](figures/cpn/Top.png)](figures/cpn/Top.pdf)

## Run the model

Open [SPoS_Issuance.cpn](model/SPoS_Issuance.cpn) in a compatible CPN simulator. Initialise the net, then run until no transitions remain enabled. The supplied configuration runs 100 epochs with 128 validators, four shards and 1,024 valid requests per epoch. The first [archived run](results/checks/issuance_runs.csv) provides the reference result for seed 12101.

| Requests | Certificates | Paid duties | Credits | Simulated ticks |
| ---: | ---: | ---: | ---: | ---: |
| 102,400 | 102,379 | 307,137 | 1,842,822 | 111,261 |

This single run checks the opening configuration. The manuscript reports estimates across seeds. The [model guide](model/README.md) explains how to select a different cap, payment, device workload or recharge condition. The [case menu](model/experiments.csv) contains 339 RQ2 configurations. Generate only the cases you need.

## Verify the results

Run these commands from this directory with Python 3.10 or later. They use the standard library and work offline. On Windows, use `py -3` in place of `python3` if needed.

```sh
python3 -B scripts/check.py
python3 -B scripts/check.py --replay
```

The first command checks the distributed files, model versions, CPN inscriptions, main tables, payment accounting and bounded state-space summaries. It also checks the three archived Access/CPN runs and the reward and cap sensitivity estimates. The second command includes those checks and independently recomputes S6 in Python for 20 seeds over 100 epochs. It compares the resulting records with digests derived from the original simulation arrays. Neither command starts a CPN simulator.

To regenerate just the main result tables from the 920 selected run records, use `python3 -B scripts/build_tables.py`. Add `--check` to compare the tables without writing them. See the [input guide](data/README.md) for a comparison against the full archive.

## Find the evidence

| Research question | Evidence |
| --- | --- |
| How does selection affect concentration and stake splitting? | [Table 6A](results/main/table_06a.csv), [Table 6B](results/main/table_06b.csv), [stake ablation](results/supplementary/S01.csv), [linkage errors](results/supplementary/S02.csv) |
| What changes with the selection rule, screening and recovery? | [Table 7](results/main/table_07.csv), [Table 8](results/main/table_08.csv), [separate switches](results/supplementary/S03.csv) |
| Were completed duties paid? | [Table 5](results/main/table_05.csv), [payment audit](results/checks/payments.csv), [recipient participation](results/supplementary/S04.csv) |
| How do workload, shards and recharge affect completion? | [Table 9](results/main/table_09.csv), [Table 10](results/main/table_10.csv), [scaling designs](results/supplementary/S05.csv), [matched contrasts](results/supplementary/S06.csv) |
| How much work falls on individual devices? | [Table 11](results/main/table_11.csv), [device metrics](results/supplementary/S07.csv), [paired differences](results/supplementary/S08.csv) |
| What changes with issuance and the election cap? | [S12](results/supplementary/S12.csv), [S13](results/supplementary/S13.csv), [cap trajectory](figures/results/FigureS12.csv) |

The [results guide](results/README.md) covers state spaces, payment examples, remaining supplementary tables and checks. The [figure guide](figures/README.md) maps the 28-page manuscript to the archived artwork and underlying plot data.

## Interpretation and citation

With one key per owner in S2, capping and square-root weighting reduced the initially largest owner's mean seat share from 5.447% to 1.878%. The separate S3 test found that splitting stake across four unlinked keys increased the same tested owner's combined share from 1.803% to 6.736%. Correct linkage removed that gain in the tested configurations.

At 128 shards with standard recharge and recovery, SPoS achieved 2.03 times the raw-ranking rate at 256 offers per shard. At 32 offers per shard, its rate was 13.74% lower. These are paired comparisons of certificates per simulated tick. Device charge is simulated. The reduced sortition comparator represents selected Algorand mechanisms. The study does not measure deployed network speed or handset energy consumption.

Cite [Deval, Dwivedi, Norta and Draheim, SPoS models, simulation data and analysis for mobile smart contract validation, v1.0.0](https://doi.org/10.5281/zenodo.25243072). The complete release includes the full event and device histories, simulator drivers and analysis code. This compact selection preserves the original model and numerical results. See [citation metadata](CITATION.cff) and [rights and attribution](RIGHTS.md).
