# Five blind tests. None cleared the full allowance.

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams is the starting point.

The clearest warning came from the fired chamber. In sector S1 the calculation falls from 377 K to 366 K between the second and last probes while the measured estimate rises from 406 K to 483 K. Even a constant shift that fixes the first reading leaves the trend wrong. The engine temperatures should be read as sensitivity estimates.

## What was frozen

The [public commitment](https://disco.tangle.tools/posts/66b0814622f045f8fc45b24e858b2e93) records `77b924a6cb7d808ad25d40073cd93a76335a450279ed50fc75f73d2ee630584a` for [the frozen file](frozen.md) at 2026-12-26T11:40:52Z. The public post is dated 2026-12-26T11:44:15Z. It preceded all five source openings. It committed equations, conditional predictions, bands and allowances. The [numerical rows](blind-predictions.csv) were produced after the keeper released inputs. Those rows themselves were never publicly prehashed.

|Source and opening, UTC on 26 Dec 2026|Finding|
|---|---|
|[Porto](https://pages.up.pt/~up209751/pdfs/JFE2006_Tee_paper.pdf) 11:45:42.412023|Nearest separate series fails. Worst side 17.12%, straight 264.10% against 15%. Exact split series at Re 31,000 unavailable.|
|[Oak Ridge](https://www.osti.gov/pages/servlets/purl/2429856) 11:45:35.488346|Friction fails at 25.48% against 15%. Below the 30% repair trigger. Heat unscored.|
|[Ceglie](https://www.politesi.polimi.it/retrieve/0daecbe3-179c-45b5-907c-ed8cc2a9853c/2026_03_Ceglie.pdf) 11:45:43.320007|Unscored. The independent inputs needed for pressure and wall temperature are incomplete.|
|[DLR chamber](https://www.jstage.jst.go.jp/article/tastj/19/1/19_19.96/_pdf/-char/en) 11:45:45.387778|Fails. Worst wall miss 117.02 K against 25 K. Worst pressure discrepancy 43.48% against 10%.|
|[DLR panels](https://elib.dlr.de/213982/1/DLR-FB-2025-10%282%29.pdf) 11:45:55.517520|Fails. CP and TV miss the factor of two. Predicted TV < CP = MV. Observed TV < CP < MV. The tie misses the required order.|

## Reading the comparisons

The [complete ledger](misses.csv) gives every point, the original sensitivity band, signed difference, PDF digest, hash time and source opening time. The rows below rank each numerical comparison by its absolute miss divided by the original allowance. A value above one exceeds the allowance. Relative errors use the magnitude of the observed value. For cycles, the miss is the larger of predicted divided by observed and its reciprocal, divided by two in the last column. Digitising precision is separate from uncertainty in the experiment.

* The tee coefficients use the nearest reported separate series at Re 32,000. Figures 3b and 4b resolve about ±0.01 and ±0.004, with half-split numbers printed in the text. Negative straight coefficients matter. A small denominator makes even a small absolute error large in percent.
* Helium friction comes from Figure 4, about ±0.00013 in f and ±400 in Re. Each friction miss exceeds 15%. No measured longitudinal Ra or equivalent sand grain was available on that tube. The frozen fallback was 20 µm.
* Chamber temperatures in Figure 11 are hot-face estimates inferred from probes. Reading precision is about ±0.5 K. The model uses 52 and 152 mm directly. The 85 and 119 mm probes are halfway between 2 mm cell starts. The stored predictions use **84 and 118 mm**, the lower of the equally near cells. No interpolation was added after opening. Pressure observations span manifold taps and include losses omitted by the passage model. Table 6 prints both pressures to 0.1 bar.
* The panel end point is rupture. MV cracked by the inspection after cycle 645. Earlier loss of useful shape is a different end point. The low-cycle rule was a guess and does not represent creep or material differences.

## Direct and nearest comparisons

† marks a difference in Reynolds number, location or pressure span as described above. These near matches cannot establish passage of an exact test.

|Quantity|Point|Predicted [band]|Observed|Miss|Allowed|Ratio|
|---|---|---:|---:|---:|---:|---:|
|K32 †|x=0.4|0.064 [0.014, 0.114]|-0.039|264.10%|15%|17.607|
|K32 †|x=0.5|0.1 [0.05, 0.15]|0.036|177.78%|15%|11.852|
|K32 †|x=0.2|0.016 [-0.034, 0.066]|-0.077|120.78%|15%|8.052|
|K32 †|x=0|0 [-0.05, 0.05]|-0.015|100.00%|15%|6.667|
|S1 wall, K|152 mm|366.28 [276.28, 456.28]|483.3|117.02 K|25 K|4.681|
|S3 drop, bar †|200 mm|2.7696 [1.8002, 3.7389]|4.9|43.48%|10%|4.348|
|S2 drop, bar †|200 mm|4.1012 [2.6658, 5.5367]|6.7|38.79%|10%|3.879|
|S1 wall, K †|119 mm (model 118)|375.4 [285.4, 465.4]|461.7|86.30 K|25 K|3.452|
|K32 †|x=0.6|0.144 [0.094, 0.194]|0.097|48.45%|15%|3.230|
|S3 wall, K|152 mm|320.96 [230.96, 410.96]|391.1|70.14 K|25 K|2.806|
|S2 wall, K †|119 mm (model 118)|352.64 [262.64, 442.64]|422.5|69.86 K|25 K|2.794|
|S3 wall, K †|119 mm (model 118)|317.66 [227.66, 407.66]|374.6|56.94 K|25 K|2.277|
|S1 drop, bar †|200 mm|5.2345 [3.4024, 7.0666]|6.5|19.47%|10%|1.947|
|S2 wall, K †|85 mm (model 84)|351.08 [261.08, 441.08]|394.5|43.42 K|25 K|1.737|
|Darcy f|Re 57400|0.022878 [0.017158, 0.028597]|0.0307|25.48%|15%|1.699|
|Darcy f|Re 43400|0.023864 [0.017898, 0.02983]|0.03156|24.38%|15%|1.626|
|Darcy f|Re 71500|0.022204 [0.016653, 0.027755]|0.02911|23.72%|15%|1.581|
|Darcy f|Re 86000|0.021703 [0.016277, 0.027129]|0.02813|22.85%|15%|1.523|
|S3 wall, K †|85 mm (model 84)|309.72 [219.72, 399.72]|347.2|37.48 K|25 K|1.499|
|Darcy f|Re 100100|0.021331 [0.015999, 0.026664]|0.0274|22.15%|15%|1.477|
|Darcy f|Re 29300|0.025522 [0.019142, 0.031903]|0.03266|21.85%|15%|1.457|
|Darcy f|Re 197100|0.020068 [0.015051, 0.025085]|0.02544|21.12%|15%|1.408|
|Darcy f|Re 113800|0.021045 [0.015784, 0.026306]|0.02667|21.09%|15%|1.406|
|Darcy f|Re 187200|0.020144 [0.015108, 0.02518]|0.02544|20.82%|15%|1.388|
|Darcy f|Re 176500|0.020235 [0.015176, 0.025293]|0.02544|20.46%|15%|1.364|
|Darcy f|Re 127400|0.020812 [0.015609, 0.026015]|0.02606|20.14%|15%|1.342|
|Darcy f|Re 165100|0.020342 [0.015257, 0.025428]|0.02544|20.04%|15%|1.336|
|Darcy f|Re 152900|0.020472 [0.015354, 0.025591]|0.02557|19.94%|15%|1.329|
|Darcy f|Re 140800|0.020621 [0.015465, 0.025776]|0.02569|19.73%|15%|1.316|
|S2 wall, K|52 mm|343.41 [253.41, 433.41]|375.2|31.79 K|25 K|1.272|
|S3 wall, K|52 mm|298.94 [208.94, 388.94]|329.2|30.26 K|25 K|1.210|
|S1 wall, K †|85 mm (model 84)|376.57 [286.57, 466.57]|406.1|29.53 K|25 K|1.181|
|Rupture cycles|CP|351 [87.75, 1404]|151|2.32×|2×|1.162|
|K31 †|x=1|1.3 [1.1, 1.5]|1.11|17.12%|15%|1.141|
|Rupture cycles|TV|270 [67.5, 1080]|133|2.03×|2×|1.015|
|S1 wall, K|52 mm|370.98 [280.98, 460.98]|347.6|23.38 K|25 K|0.935|
|Rupture cycles|MV|351 [87.75, 1404]|645|1.84×|2×|0.919|
|S4 wall, K|52 mm|373.3 [283.3, 463.3]|354.6|18.70 K|25 K|0.748|
|S4 drop, bar †|200 mm|4.5816 [2.9781, 6.1852]|4.9|6.50%|10%|0.650|
|S4 wall, K †|85 mm (model 84)|378.47 [288.47, 468.47]|365.1|13.37 K|25 K|0.535|
|K31 †|x=0.8|1.064 [0.864, 1.264]|0.99|7.47%|15%|0.498|
|K32 †|x=0.8|0.256 [0.206, 0.306]|0.244|4.92%|15%|0.328|
|S4 wall, K|152 mm|387.53 [297.53, 477.53]|380.8|6.73 K|25 K|0.269|
|S4 wall, K †|119 mm (model 118)|373.41 [283.41, 463.41]|379.3|5.89 K|25 K|0.236|
|K31 †|x=0.4|0.856 [0.656, 1.056]|0.83|3.13%|15%|0.209|
|K31 †|x=0|1 [0.8, 1.2]|0.98|2.04%|15%|0.136|
|K31 †|x=0.6|0.916 [0.716, 1.116]|0.9|1.78%|15%|0.119|
|K31 †|x=0.5|0.875 [0.675, 1.075]|0.86|1.74%|15%|0.116|
|K31 †|x=0.2|0.884 [0.684, 1.084]|0.89|0.67%|15%|0.045|

## Different quantities, shown separately

These numerical gaps never earn a pass. The same thresholds are shown for scale only.

* Oak Ridge Figure 5 plots Nu × (Tb/Tw)⁻⁰·⁴⁵, with reading precision about ±2. The frozen result predicts ordinary Nu. Without the local ratios, the heat miss against the 20% allowance is **not on file**.
* Porto Figure 17 gives combined dissipation near Re 31,000, read to about ±0.01. The derived prediction combines both frozen components as x K31 + (1 − x) K32. The combined coefficient was unavailable as a separate frozen target.
* The chamber peak below is the maximum over matched probe sites in each series. The true maximum anywhere on the wall was not measured. At S2 only three markers are available.

|Quantity|Point|Predicted [band]|Observed|Miss|Allowed|Ratio|
|---|---|---:|---:|---:|---:|---:|
|Combined KD|x=0|0 [-0.05, 0.05]|-0.02|100.00%|15%|6.667|
|Combined KD|x=0.2|0.1896 [0.1096, 0.2696]|0.1|89.60%|15%|5.973|
|S1 sampled peak, K|4 markers|376.57 [286.57, 466.57]|483.3|106.73 K|25 K|4.269|
|S3 sampled peak, K|4 markers|320.96 [230.96, 410.96]|391.1|70.14 K|25 K|2.806|
|S2 sampled peak, K|3 markers|352.64 [262.64, 442.64]|422.5|69.86 K|25 K|2.794|
|Nu vs compensated Nu|Re 56200|114.9 [80.429, 149.37]|217|47.05%|20%|2.353|
|Nu vs compensated Nu|Re 70300|137.78 [96.446, 179.11]|233|40.87%|20%|2.043|
|Nu vs compensated Nu|Re 84100|159.5 [111.65, 207.35]|255|37.45%|20%|1.873|
|Combined KD|x=0.4|0.3808 [0.2708, 0.4908]|0.3|26.93%|15%|1.796|
|Nu vs compensated Nu|Re 97500|180.09 [126.06, 234.11]|277|34.99%|20%|1.749|
|Nu vs compensated Nu|Re 110900|200.28 [140.2, 260.36]|299|33.02%|20%|1.651|
|Nu vs compensated Nu|Re 123600|219.11 [153.38, 284.84]|319|31.31%|20%|1.566|
|Nu vs compensated Nu|Re 135500|236.52 [165.56, 307.47]|332|28.76%|20%|1.438|
|Nu vs compensated Nu|Re 146700|252.72 [176.9, 328.54]|345|26.75%|20%|1.337|
|Nu vs compensated Nu|Re 175400|293.55 [205.48, 381.61]|400|26.61%|20%|1.331|
|Nu vs compensated Nu|Re 167000|281.69 [197.18, 366.2]|380|25.87%|20%|1.294|
|Nu vs compensated Nu|Re 156900|267.34 [187.14, 347.54]|360|25.74%|20%|1.287|
|Combined KD|x=1|1.3 [1.1, 1.5]|1.11|17.12%|15%|1.141|
|Combined KD|x=0.8|0.9024 [0.7324, 1.0724]|0.83|8.72%|15%|0.582|
|Combined KD|x=0.6|0.6072 [0.4672, 0.7472]|0.57|6.53%|15%|0.435|
|S4 sampled peak, K|4 markers|387.53 [297.53, 477.53]|380.8|6.73 K|25 K|0.269|

## Missing comparisons

The straight outlet at complete diversion has no coefficient on file. S2 has no 152 mm experimental marker. Their predictions are retained in the ledger.

Ceglie gives nominal hydraulic diameter and Reynolds numbers. Independent dimensional heated length, side lengths, flow rates and a spatially imposed heat input are missing. The thesis fits heating to measured outlet temperature. Reversing that fit would use the test answer as an input. The frozen rule therefore produces **no score** against 15% and 25 K. The ledger includes all six clean-trial pressure differences and 36 solder-interface readings, plus the missing later trial. Pressure taps span a nozzle and diffuser. Base temperatures refer to a solder interface. Neither quantity fixes a passage-only boundary condition.

The four-of-five gate, including a successful Haynes methane comparison, remains unmet. Rebuild this ledger offline with `python source/score.py` after generating the predictions. The script holds the keeper's transcribed observations and opening log.
