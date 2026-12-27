# The hot spot moved off the throat

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams is the starting shape. All results below are reduced-model estimates at full nominal flow, without the parent temperature or pressure adjustment.

**The second search gave 888 K (860 to 948 K) at 104.49 bar.** A posted groove deepened to the same loss gave 1,040 K. The new combination uses individual side lengths found in the papers below. No one paper demonstrates that whole section, its transitions, rib widths or count. The strict square-section search failed. These are comparisons within a reduced model, with no physical validation.

The turn came when a more finely sampled pressure calculation admitted a shape the first screen had discarded. In power.py the 68-station screen keeps eight lowest fin estimates for each of eight finishes and four heat exponents. Solve those eight by transverse conduction, then check each winner with 260 stations. At 50 µm and the fitted exponent, the candidate in power.csv has width 0.914 mm and 128 throat passages. Its depths at the seven stations below are unchanged from the first candidate. Counts are 512, 256, 128, 128, 128, 256 and 256. The rib is local circumference divided by count minus width. The full axial inputs and section values are in redrawn.json. The cut in redrawn.3mf shows six pitches.

Using promote.py, the 68, 132 and 260 station solves gave 889.63, 888.49 and 888.08 K with transverse refinements 8, 16 and 32. Peak location on the last grid is 19 mm into the chamber side of the throat. The grid index is 0.28 K. At 260 stations the peak advantage is 151.45 K with loss matched within 0.00001 bar. Two heat sensitivities at transverse resolution 12 give an advantage of 140 to 176 K. See redraw-checks.json. The lower resolution winner alone reads 888.82 K. The power table uses full 9.13 kg/s throughout and rejects pressure over 110 bar.

The coarsely screened set suggested a minimum at 25 µm with an exponent of 0.409. Repeating the screen on the finer axis moved that minimum to the last sample at 50 µm. At 0.266 it is 0.78125 µm. At 0.487 and 0.6 it is 50 µm. These samples do not pin down an interior optimum near 20 µm or a unique threshold exponent. None isolates a methane heat law.

## First pass

An earlier candidate using published lengths in a new combination gave 910 K at 86.77 bar. At that same loss the original shape with uniformly scaled depths gave 1,065 K. The 155 K difference exceeds the 30 K numerical target. A narrower search using only two exact square sections reported in one paper missed the target. The new combination, transitions and copper material have no matching printed specimen on file. These calculations cannot establish the record under all the commissioned gates.

## Why a second grid changed the comparison

Twenty sections suggested 908 K, a hot spot 38 mm toward the chamber, and 104.84 bar. The sharp change in depth was poorly sampled. With 68, 132 and 260 stations the loss changed from 88.11 to 87.05 to 86.77 bar and the hottest slice settled 23.75 mm toward the chamber from the throat. Copper peaked at 911.25, 910.53 and 910.09 K. The grid convergence estimate is 0.86 K for the peak, with no allowance for unresolved fluid effects. A fresh match at 86.77 bar was necessary. The 260-station sensitivity at n=12 across heat exponents 0.266 to 0.487 spans 880 to 974 K, with a 144 to 179 K advantage over the newly matched comparator. The thermal notes describe why this range omits much of the true uncertainty.

## Search and evidence

[Gradl et al., Table 2 and §2.1](https://doi.org/10.1016/j.matdes.2025.113673) give nominal 2.54 and 2.95 mm square samples. [Stimpson et al., Table 1](https://www.researchgate.net/publication/286393549_Roughness_Effects_on_Flow_and_Heat_Transfer_for_Additively_Manufactured_Channels) report individual side lengths 0.914, 1.016, 1.321 and 2.032 mm across several rectangular coupons. [Searle et al.](https://www.osti.gov/servlets/purl/1819281) report 4.19 and 4.98 mm sides in other sections. Some of these are heights reused here as widths. The exact nominal pair 1.016 × 2.032 mm and the deeper parts of the selected channel are conjectural combinations.

The finite search varies count, width and axial depth profile. Rib width follows from circumference per groove minus width, with a guessed lower bound 0.4 mm. It retains the original count ratios and contour. Width options span 0.914 through 2.95 mm and the middle count goes from 24 to 144 by eights. Depth choices are discrete at seven stations with linear transitions. The result is a comparison of sampled candidates. It gives no global optimum. Keeping the feed term fixed at 0.644 bar despite the new groove count is another assumption. The network's changed outlet mapping, local losses, curved geometry, thermal stresses and interrupted ribs have no independent verification.

At 50 µm, 358 of 1,856 candidates meet the 110 bar cap on the coarse grid. A one-dimensional insulated-tip fin estimate ranks them. The five eligible exact square sections and 20 best estimates among 353 recombinations undergo the full 20-section calculation. Among the exact square sections, the best was 2.54 mm at count 56 with 1,127 K at 94.81 bar. That is 71 K hotter than its equal-pressure comparator. For each comparator a scalar root solve multiplies all posted depths by one factor to match loss.

The initial exploratory geometry has 1.016 mm width and the following sampled dimensions. Rib values at intermediate sections follow directly from the specified local count and radius.

| z in mm | 450 | 155 | 38 | 0 | −38 | −95 | −210 |
|---|---|---|---|---|---|---|---|
| depth in mm | 4.98 | 4.98 | 4.98 | 2.032 | 4.98 | 4.98 | 4.98 |
| count | 480 | 240 | 120 | 120 | 120 | 240 | 240 |

Run `python search.py` inside source. redraw.csv reports the eight coarse comparisons for both families. first-design.json carries that initial geometry and coarse profile. first-checks.json records the refined profile comparison and geometry hashes. New combinations go beyond the depth range used by the trained map. This search solves the sections directly.

## Which power changes the ordering?

Hold the pressure law and the mass rates fixed. Solve for the exponent that makes two peaks equal, changing the thermal enhancement only. The following are zeros of paired temperature differences, calculated with 68 stations and n = 8 in [crossover.py](source/crossover.py). The [trial values](crossover.json) show exactly which two geometries and flows enter each comparison.

| Two finishes, µm | Equal peaks at exponent | Interpretation |
|---|---:|---|
| 3.125 and 6.25, parent flow solution | 0.414 | The 0.409 fit is far too close to choose confidently between them. |
| 0.5 and 50, parent flow solution | 0.753 | It takes much stronger heat enhancement to recover the mirror temperature after the large flow loss. Bulk properties at 50 are extrapolated. |
| 0.78125 and 50, two different redrawn profiles | 0.320 | The two candidates exchange rank within the observed spread of CO₂ heat powers. |

The last row compares only the winners selected at exponents 0.266 and 0.409. Intermediate shapes or finishes might beat both. The calculation cannot measure the exponent in methane. It explains why an answer as precise as “polish to 3 µm” is hard to defend.
