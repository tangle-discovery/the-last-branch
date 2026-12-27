[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams

# A millimetre cannot explain 117 K

This separate diagnostic uses the opened [DLR methane data, Table 6 and Fig. 11](https://www.jstage.jst.go.jp/article/tastj/19/1/19_19.96/_pdf/-char/en). It leaves the [blind ledger](misses.csv) untouched. The original calculation sampled two inside positions a millimetre early and covered less plumbing than the pressure measurements. Could either change explain the wrong slope?

| S1 case | 52 mm | 85 mm | 119 mm | 152 mm |
|---|---:|---:|---:|---:|
| Hot face inferred from probes, K | 347.6 | 406.1 | 461.7 | 483.3 |
| Exact sites, constant heating | 371.0 | 376.7 | 375.2 | 366.3 |
| Heating inferred by the paper | 362.7 | 371.2 | 373.2 | 367.2 |
| Inferred heating and prescribed pressure | 362.6 | 370.9 | 372.2 | 365.2 |

At the exact sites the endpoint error remains 117 K. Even using the paper's inverse heat distribution at the wall and linearly interpolating between manifold pressures, the last estimate misses by 118 K. The latter is a sensitivity, since actual pressure inside the passage is unknown. It uses observations and earns no blind credit. Both alternatives still predict cooling from the second site to the last.

At each station, invert only the existing fin equation for the film coefficient that would match the observed wall estimate. With uniform heating, that factor relative to the model falls from 1.21 to 0.81, 0.57 and 0.45. A constant shift or a single fitted multiplier would leave a large spatial error. The paper discusses possible heat transfer deterioration in S1. The inversion does not identify a mechanism. It also absorbs any errors in heating, geometry and how the wall temperature was inferred. These factors were never applied to the engine.

The 1 mm march in source/probes.py repeats the original equations, evaluates linear flux at cell centres for enthalpy and at the probe for the wall, and writes all 45 available comparisons to probes.csv. Pressure in the first two rows of model estimates is marched independently. The case hash covers the sector inputs, rib and wall in mm, conductivity in W/(m K), roughness in µm and length in mm. No new source was treated as blind.
