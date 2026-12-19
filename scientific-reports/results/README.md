# Results and checks

[Main result CSVs](main/) follow the article's Tables 5–11. Table 6 has two panels. The [input guide](../data/README.md) explains each denominator, seed set and source. The [plot data](../figures/results/) include estimates for Figures 3, 4 and S12.

## Supplementary results

| Files | Interpretation |
| --- | --- |
| [S1](supplementary/S01.csv) and [S2](supplementary/S02.csv) | Separate the effects of stake transformation and splitting across keys. S2 includes imperfect tags. |
| [S3](supplementary/S03.csv) and [S4](supplementary/S04.csv) | Separate screening from recovery, then compare payment completeness with the share of registered key-epochs receiving a payment. |
| [S5](supplementary/S05.csv) and [S6](supplementary/S06.csv) | Compare fixed and growing resources, workload and recharge. [Additional contrasts](supplementary/rate_contrasts.csv) report the 512-offer test and relative speedup. |
| [S7](supplementary/S07.csv), [S8](supplementary/S08.csv) and [S9](supplementary/S09.csv) | Device workload, paired differences and bounds on exposure to the stake cap. |
| [S10](supplementary/S10.csv) and [S11](supplementary/S11.csv) | Validator density, admission tests and certificates under four selection rules. |
| [S12](supplementary/S12.csv) and [S13](supplementary/S13.csv) | Reward and cap estimates and matched differences against the uncapped square-root control. |

## Verification scope

- **Payments.** [120 seed summaries](checks/payments.csv) reconcile one proposal and two vote duties per certificate. [Run 1, epoch 1](checks/witness.csv) shows all 192 payments. Key 23 proposed transactions 1, 25 and 33 and earned 18 credits from those proposals. Each vote is credited separately.
- **Bounded exploration.** The [47 cases](checks/state_space.csv) comprise 42 reference cases and five device cases. The [18 issuance cases](checks/issuance_state_space.csv) form a separate set. Each fixed input gives 449 reachable markings, 976 arcs, one intended terminal and zero unintended dead markings. A terminal can include unserved requests. These finite checks do not establish liveness or security for arbitrary inputs.
- **Issuance.** The [360 trajectories](checks/issuance_runs.csv) use 18 conditions and 20 matched seeds. Forty rows repeat controls from the device study. The checks recompute the point estimates in S12 and S13. Use the full archive for bootstrap intervals. A cap of zero means uncapped. The cap fraction uses balances at the opening of an epoch.
- **Native simulator output.** [Access/CPN traces](checks/native/) cover runs 1, 301 and 141 at seed 12101. The [checker](../scripts/check_native.py) reads 300 epoch reports, follows 38,400 individual balance updates and verifies 384 terminal balances. The full archive includes per-device work records and comparison with the earlier instrumented model.
- **S6 replay.** The [Python reference](../scripts/s6_reference.py) recomputes S6 for seeds 4101–4120. [Expected totals and digests](checks/s6_expected.csv) come from archived arrays in `study/integrated/study/records.npz`, runs 101–120. Each epoch contributes E, I, J and A records in that order, followed by O records for owners 1–64. Each record has the type, run ID, epoch, owner ID for O only, and integer values. Fields use tabs and each record ends in LF. One SHA-256 digest covers each trajectory.

The verification command checks the saved graph summaries and native traces. Rebuilding the graphs and running fresh simulations require the corresponding tools in the [full archive](https://doi.org/10.5281/zenodo.25243072).

## Archive locations

All main and supplementary output tables come from `SPoS/results/`. The [47-case summary](checks/state_space.csv) comes from `study/lightweight/bounds/summary.csv`. The 18-case summary, run totals and native reports come from `study/issuance/`. The payment data come from `study/integrated/payments/`. The compact package uses the release's original `replay/s6_reference.py`.
