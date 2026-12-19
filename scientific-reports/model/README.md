# Selecting a simulation

The seven-page [issuance model](SPoS_Issuance.cpn) is the starting point. Its top page opens with a single token in `P_RunConfig`. Change that marking in a working copy and initialise again before running. The model format is CPN Tools 4.0.1, XML format 6. The archived native checks used Access/CPN 2.2.0.

## Issuance and cap sensitivity

| Initial token | Configuration |
| --- | --- |
| ``1`capcase(1000,6,0)`` | Default SPoS, election cap 1,000, six credits per duty |
| ``1`capcase(5000,1,0)`` | Election cap 5,000, one credit per duty |
| ``1`capcase(0,6,0)`` | Uncapped square-root control with fitness and waiting |
| ``1`rawcase(6,0)`` | Raw balance ranking with reserves |

Caps are 500, 1,000, 2,000 and 5,000. Zero disables the cap. Payments are 1, 3 or 6. The last argument is the seed offset, from 0 through 19, added to 12101. Capping changes the election weight while balances continue to accumulate. Each certificate earns one proposal payment and two vote payments.

## Other study designs

Run the following commands from the parent `scientific-reports` directory. The first creates the three other archived model versions locally. The next two each generate just one configured case. Files go to `generated/`. The script preserves any differing file that already exists.

```sh
python3 -B scripts/models.py
python3 -B scripts/models.py --case 6 --offset 0 --cutoff 49
python3 -B scripts/models.py --case 430 --offset 0
```

| Reconstructed file | Opening token | Intended use |
| --- | --- | --- |
| SPoS_RQ2.cpn | ``1`rq2(6,0)`` | S6, seed 4101. Expect 6,383 certificates from 6,400 offers, 19,149 duties and 7,204 ticks. |
| SPoS_RQ2_FullRecharge.cpn | ``1`rq2(430,0)`` | Full recharge after each epoch, cases 425–436 only |
| SPoS_LW.cpn | ``1`lwcase(15,0)`` | Device study, SPoS with recovery and 1,024 offers per epoch |

For the device study, cases 1–5, 6–10 and 11–15 use 128, 512 and 1,024 offers per epoch respectively. Within each block the rules are traditional PoS, reduced sortition, SPoS, raw ranking with recovery and SPoS with recovery.

### RQ2 menu

`--case` takes a [case ID](experiments.csv), not a scenario label or a run ID. The seed equals the listed base seed plus `--offset` (0–19). The selector chooses the correct recharge model. The default mobile threshold is 53. Only cases 5, 6, 12 and 26 support threshold tests at 45, 49, 53, 57 and 61.

| Case IDs | Comparison |
| --- | --- |
| 1–6 | Reference scenarios S1–S6 |
| 39, 41, 40, 2 | S2 with neither transformation, cap only, square root only, both |
| 125–127 and 128–130 | S3 with one, two or four keys, unlinked then grouped |
| 11, 12, 19, 5 and 25, 26, 33, 6 | Screening and recovery switches for S5 and S6 |
| 65–80, 83, 85, 86, 88–92, 96 | Validator density and admission tests, including invalid and empty batches |
| 201–228 | Two to 128 shards with 32 validators and 32 offers per shard |
| 229–252 and 213–216 | Fixed 512 validators and 512 offers across shard counts |
| 265–268 | Four selection rules at 1,024 offers and four shards |
| 419–424 | Low and high load at 128 shards, 4,096 validators |

[Variant metadata](variants.json) stores the SHA-256 hashes and the small edits needed to reconstruct each original study net from its parent. Each edit replaces a zero-based half-open range of source lines. The script applies edits in reverse order, checks the exact file digest, parses the XML and checks the opening token. The generated case files then change only the selected marking and threshold. The [complete release](https://doi.org/10.5281/zenodo.25243072) contains the original versions, batch execution tools and simulator requirements.
