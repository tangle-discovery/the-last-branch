# A closer contour changes the hottest copper by about 7 K

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams supplied the rounded copper triangles. The initial guessed taper missed 37 of 40 inner-radius checks. Replacing it with a ray-sampled profile lowered the intact, polished estimate by 6.58 K at fixed flow. **It still gives 1,081 K**, above the 1,000 K comparison line in the commission.

## Paired calculation

Each row uses the weakest local share from the original unadjusted network with 384 mouths and a 0.6 fork coefficient. The share stays constant across each pair. The table gives the calculated changes due to profile only. The feed and pump were never rebalanced against the new shape. Jacket loss excludes the tree. Decimal places help reproduce differences and imply no measured precision.

| Open tips | Grain µm | Share | Initial K | Sampled K | Change K | Initial bar | Sampled bar |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 0.5 | 1.000000 | 1087.409 | 1080.832 | −6.577 | 108.997 | 109.209 |
| All except one | 0.5 | 0.999995 | 1087.412 | 1080.835 | −6.577 | 108.996 | 109.208 |
| Opposite pair | 0.5 | 0.931180 | 1129.125 | 1122.186 | −6.939 | 100.737 | 100.927 |
| Sibling pair | 0.5 | 0.855335 | 1181.389 | 1174.175 | −7.214 | 91.662 | 91.849 |
| One | 0.5 | 0.690685 | 1321.667 | 1314.633 | −7.033 | 71.868 | 72.095 |
| All | 50 | 0.476763 | 1316.304 | 1308.624 | −7.680 | 124.527 | 125.026 |

At 50 µm the imposed share is outside the trained range, and both marches cross the 625 K [methane property limit](https://coolprop.org/fluid_properties/fluids/Methane.html). The single-tip initial march crosses that limit too. The rough sampled case already demands over 125 bar in the jacket alone. Its fixed flow is an extrapolation for comparing contours, with no claim the pump could sustain it.

## What was held fixed

Of 187 stations measured across the parent, 175 lie between +450 and −210 mm. Both profiles share that grid. Adding both sides of the three count changes gives 181 sections per case. Groove depth follows the original linear interpolation and count changes at the original midpoints. The sampled radius changes wetted pitch, path length and assumed local heat through the same area law. The thermal mesh uses n=8 in both members of each pair. This is why the initial values here differ slightly from the separate 20-section interactive table.

Run `python contour-test.py` in source after the contour and original table have been rebuilt. The script checks the original parameter digest, ray medians and the separately reconstructed file hash. contour-results.json contains the paired geometries and all 12 comparisons. The second six rows repeat the control at shares from the parent-adjusted network. Only flow shares are borrowed. Wall temperature and jacket pressure are unadjusted throughout. See source/solid.md for sampling and source/thermal.md for the heat model and its limitations.
