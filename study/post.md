[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams

**On the parent’s baseline, rough skin heats the copper more than losing 30 well-spaced feeds, but losing the next feed matters most, taking it from 968 K (956 to 1,013) to 1,145 K (1,078 to 1,291).**

# The last branch

[Open the experiment](index.html). Drag the machine apart and back. Guess how many ends it can lose. Leave two opposite, try two together, then take one away. Follow a groove and stroke along it or across it. The figure beside the machine is 1.80 m tall.

The parent team saw the benefit of balancing routes through a tree. That helps at the forks. The detail that changed the answer is just under the lip. **All 32 routes meet again** before the first of 384 grooves. The ring can supply a missing neighbour. The pressure around it decides what each mouth receives.

| What remains | Peak K | Model span K | Flow kg/s |
|---|---:|---:|---:|
| 32 almost polished | 968 | 955 to 992 | 9.13 |
| Two opposite | 968 | 956 to 1,013 | 9.13 |
| Two sharing the last fork | 986 | 957 to 1,065 | 8.87 |
| One | 1,145 | 1,078 to 1,291 | 6.88 |
| 32 with 50 µm grain | 1,079 | 1,034 to 1,174 | 5.31 |
| 32 with 3.125 µm grain | 906 | 885 to 949 | 9.13 |

[Compare the curves on both temperature scales](curves.svg). These are [network results](breaking.csv) at a fixed supply with a demand cap. [The skin sweep](fixed-skin.csv) restores the whole tree. The spans vary the heat law, fork losses and final branch resistance separately. They carry no probability. Grey readings include extrapolation. In particular, the rough case and the upper single-branch case take bulk methane past the [625 K property limit](https://coolprop.org/fluid_properties/fluids/Methane.html).

**Why two is uncertain.** The first calculation left both opposite feeds comfortably below 1,000 K. In a [three-dimensional flow check](sector.md) a single jet carrying sixteen shares cost 32.60 bar against 21.89 in the network. The mesh is coarse. Including that disagreement pushes the range over the line. Three well-spaced tips still hold across the tested span. The stronger claim that two are enough depends on the junctions. The [independent calculation](second.md) differs substantially on temperature.

**What the game assumes.** Before adjustment the intact, almost polished model already gives 1,088 K (1,075 to 1,112) at 110 bar. It fails even with every branch. The game asks how much damage the parent estimate could absorb. It shifts peaks by −120 K and scales jacket pressure loss by 0.781 to reproduce 968 K and 86 bar. A closer [contour match](contour-results.md) accounts for only about 7 K. Neither temperature scale is validated. The visible cuts stand for sealed branches. A leak is a different problem.

## A reversal inside the property range

The comparison that changed my answer came before the very rough end. Keep all the feeds and move from 0.5 to 3.125 µm. The game predicts **62 K cooler**. The direct calculation predicts **15 K hotter**. Both stay inside the methane property table. The constant temperature shift cancels when we subtract. The difference comes from the pressure adjustment. It lets the game keep all 9.13 kg/s, while the direct model falls to 7.95 kg/s. That lost flow outweighs the stronger heat transfer.

| Change in hottest copper | Game | Direct |
|---|---:|---:|
| 32 to two opposite, polished | +0.2 K | +41.7 K |
| 32 to two together, polished | +17.9 K | +94.0 K |
| Two opposite to one, polished | +176.7 K | +192.5 K* |
| Intact, 0.5 to 3.125 µm | −61.9 K | +14.7 K |
| Intact, 0.5 to 50 µm | +111.0 K* | +229.0 K* |

\* Bulk methane exceeds 625 K. Direct flow at 50 µm is also below the tested half-share boundary. The ranking of the last cut against the roughest skin reverses between columns, but the starred comparisons cannot settle it.

Try **Which mattered more?** after a stroke. The [paired comparisons](contrast.csv) use a common exponent on both sides of each difference. The first two columns of results above use 0.409 and fork coefficient 0.6. The file also changes the fork coefficient K to 0.3 and 1.0, or multiplies terminal resistance by j = 1.85. Each hydraulic case is evaluated at all three heat exponents. In all twelve combinations the change to 3.125 µm cools the adjusted model and heats the direct one. The heat exponent alone cannot settle this question. The most useful missing evidence is the actual jacket pressure loss as a function of flow for a surface with measured drag.

**Where the sign changes.** Keeping supply pressure fixed, vary the loss assumed for the nearly polished, intact reference. In the [network calculation](sign-threshold.json), 0.5 and 3.125 µm give the same peak at a reference loss of **106.8 bar**. Below that value the extra texture cools the wall. Above it the wall gets hotter. The weaker and stronger heat laws move the crossover to 102.3 and 109.2 bar. These are sensitivity results for the assumed pressure curve, with no measured crossover on file. The search bracket measures the precision of the calculation only.

The [three-grid check](contrast-check.json) holds each network share fixed and repeats the section calculation at the nominal fork coefficient. All six pairs retain their sign on 20, 36 and 68 stations. The largest change between the page and finest grid is 0.165 K. Two direct pairs lack convincing convergence order. For these the report uses three times the full grid span as an error indicator. This checks the copper calculation at the stated flows. It does not validate those flows.

## The predictions, scored against the centre estimates

These refer to [the filed guesses](predictions.md). Bounds are distinguished from point guesses.

1. **Yes** for both under 1 K. Losing any one tip adds at most 0.004 K here.
2. **Yes** for both opposite-pair bounds. The rise is 0.16 K. **No** for the next cut within 75 to 160 K. The rise is 177 K. **Yes** for our broader 50 to 180 K. Flow falls 24.6%, near the quarter predicted and more than our 20%.
3. **Yes** for both temperature bounds. Changing 0.5 to 50 µm adds 111 K. Flow left rounds to 58%, as predicted, below our 60%. The change exceeds both point estimates.
4. **Yes** for about 3 µm on the parent baseline. The 3.125 and 6.25 µm samples differ by only 0.3 K. The direct minimum is at 1.5625 µm. **No** convincing support for either proposed minimum after redrawing or for a necessary power of 0.6. The [fine screen](power.csv) at the fitted 0.409 favoured 50 µm among eight samples. [Nine CO₂ observations](calibrate.md) inform that exponent. Neither our 0.45 guess nor the fitted value is a measurement in methane.

## Records still open

* [The best exploratory redraw](search.md) gave 888 K (860 to 948) at 104.49 bar, 151 K cooler than the posted profile deepened to the same pressure loss. Its individual lengths appear in published coupons. The combination is conjectural. Keeping only the two documented square sections made the best one 71 K hotter than its comparator. [Three-dimensional cut](redrawn.3mf) and [dimensions](redrawn.json).
* [None of five blind tests](misses.md) passed in full. The [public hash](https://disco.tangle.tools/posts/66b0814622f045f8fc45b24e858b2e93) preceded access. The Haynes test lacks independent inputs for a score. No blind methane record. [Every row](misses.csv) and [why the miss persists](probes.md).
* [Copper deformation](cycle.md) depends strongly on restraint. Credible firing life, grid-converged jet loss, a measured methane roughness law and a public experiment on this tree at the stated flow are all missing. No single-tip record.

[Network](source/network.md) · [Heat and grids](source/thermal.md) · [Solids](source/solid.md) · [How to check the files](README.md) · [Review](testing.md)
