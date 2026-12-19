# SPoS figures and plot data

Main figure numbers follow the 28-page Scientific Reports revision. The S numbers follow the [Zenodo supplement](https://doi.org/10.5281/zenodo.25243072). All PDFs retain the archived artwork. The [PNG preview](cpn/Top.png) is a rendering of the top page.

| Main figure | Supplement | Diagram or plot | Plot data |
| --- | --- | --- | --- |
| 1, p. 7 | S1 | [Overall agent-oriented goal model](aom/AOM01.pdf) | |
| | S2 | [Ownership and concentration](aom/AOM02.pdf) | |
| | S3 | [Mobile validator selection](aom/AOM03.pdf) | |
| | S4 | [Accountability and incentives](aom/AOM04.pdf) | |
| 2, p. 13 | S5 | [Top-level Colored Petri Net](cpn/Top.pdf) | |
| | S6 | [P00 · Run initialisation](cpn/P00.pdf) | |
| | S7 | [P01 · Epoch and device preparation](cpn/P01.pdf) | |
| | S8 | [P02 · Parallel shard dispatch](cpn/P02.pdf) | |
| | S9a, S9b | P03 · Public election and recovery, [print view](cpn/P03_print.pdf) and [full page](cpn/P03.pdf) | |
| | S10 | [P04 · Shard finality and duties](cpn/P04.pdf) | |
| | S11 | [P05 · Epoch accounting and feedback](cpn/P05.pdf) | |
| 3, p. 21 | | [Stake, committee membership and rewards](results/Figure3.pdf) | [28 points](results/Figure3.csv) |
| 4, p. 23 | | [Load and scale sensitivity](results/Figure4.pdf) | [56 points](results/Figure4.csv) |
| | S12 | [Cap exposure at each election](results/FigureS12.pdf) | [1,200 points](results/FigureS12.csv) |

## Reading the model

Figure 2 shows the issuance study's opening token ``1`capcase(1000,6,0)`` in `SPoS_Issuance.cpn`. The same hierarchy supports other experiments with different initial markings. P03 has one additional print view of the same model page. The [56 arcs](cpn/CPN_arcs.csv) and [six nonempty guards](cpn/CPN_guards.csv) give the exact inscriptions, including `shardJobTokens cxPrep` on P02 and `cxAcc` on P05 where lines overlap the text.

## Reading the results

- Figure 3a combines all keys of one owner over 200 epochs. Panels b–d use 100 epochs. Panel d counts key-epochs with a payment. Duty payment completeness has a separate denominator.
- Figure 4a–b varies demand at 128 validators and four shards. Panels c–d vary shard count with 32 validators and 32 offers per shard. Throughput is measured in certificates per simulated tick.
- Each main-figure estimate averages 20 matched trajectories. The endpoints give 95% bootstrap intervals for each series. For S12, each observation gives the percentage of 2,560 key-run pairs at the cap before that election.

## Source mapping

In the Zenodo archive, `figures/results/Figure6` and `Figure7` correspond to Figures 3 and 4 here. Only the filenames and the CSV `figure` column changed. The archive's `figures/results/extract.py` checks the coordinates from seed records using NumPy and pandas. Rendering also requires Matplotlib and the archived study scripts.

The seven CPN exports come from `figures/cpn/`, and the arc and guard lists from `study/article/RQ2fig/`. The goal models, P03 print view (`CPN_03.pdf`) and S12 (`CapTrajectory.pdf`) come from `supplement/figures/`. The S12 data come from `results/FigureS12.csv`.
