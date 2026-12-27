# Even the cooler groove can yield on reversal

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams supplied the starting geometry.

**Exploratory calculation. The available data cannot bound firings or rank the two shapes by life.** How firmly the surrounding metal holds the copper changes whether the same point continues to deform plastically on reversals.

## A point on each hot face

The [equal-loss comparison](search.md) uses 50 µm equivalent sand grain at nominal flow. The comparator follows the posted contour with its groove depths multiplied to match the candidate's pressure loss. The candidate's hottest point moved away from the throat. That change is why both locations appear below.

The guessed cycle takes one surface point from 400 °C to the local steady hot temperature and back. The reference of 400 °C keeps the comparison inside the chosen material tables. It has no measured connection to a cold engine. The fraction restrained is the part of free expansion blocked by the surroundings. A zero fraction gives zero mechanical strain in this one-dimensional thought experiment. The other fractions below are guesses too.

|Location|Wall K|Expansion blocked|Mechanical range|Plastic range on loop 3|Stress at hot end|
|---|---:|---:|---:|---:|---:|
|Matched throat, z = 0 mm|1039.5|25%|0.166%|0.000%|-64.6 MPa|
|Matched throat, z = 0 mm|1039.5|50%|0.332%|0.089%|-64.6 MPa|
|Matched throat, z = 0 mm|1039.5|100%|0.664%|0.421%|-64.6 MPa|
|Candidate throat, z = 0 mm|871.5|25%|0.088%|0.000%|-70.1 MPa|
|Candidate throat, z = 0 mm|871.5|50%|0.175%|0.000%|-97.9 MPa|
|Candidate throat, z = 0 mm|871.5|100%|0.351%|0.066%|-97.9 MPa|
|Candidate peak, z = -19 mm|888.1|25%|0.095%|0.000%|-76.1 MPa|
|Candidate peak, z = -19 mm|888.1|50%|0.190%|0.000%|-94.6 MPa|
|Candidate peak, z = -19 mm|888.1|100%|0.381%|0.100%|-94.6 MPa|

The matched loss is 104.49 bar. The unmodified posted shape is a separate case. Its raw 50 µm full-tree calculation gives a minimum flow share of 0.477 and a diagnostic throat temperature of 1315 K. The flow and material limits both fail for that point, so its strain remains unresolved.

## Why the strain depends on the assumptions

The thermal march uses the 260-station spacing and the 32-cell transverse refinement of the paired calculation. The wall field does not feed back into the imposed heat flux or the bulk march. This script therefore resolves the selected solid sections at that refinement and checks the peak and pressure against [the paired fields](redraw-checks.json).

At temperature T the imposed mechanical strain is minus the restraint fraction times the integral of expansion coefficient from the reference to T. At each step the trial stress is `E × (mechanical strain − plastic strain − creep strain)`. The model clips the stress to a symmetric interval and carries excess strain into the plastic part. Negative stress means compression. Report the maximum minus minimum at the same point, including the return. Compare 100 with 200 increments each way. The [numerical file](cycle.json) includes the first and third loops and the change on refinement.

[Park et al., NASA slide 14](https://ntrs.nasa.gov/api/citations/20220016247/downloads/ASTM_ICAM_Material%20Properties_10-31-2022_FInal.pdf#page=14) give temperature-dependent GRCop-42 expansion coefficients. Treating these as local slopes is an assumption. A second calculation treats them as means from 20 °C. [Bulloch et al., Table 2](https://damassets.autodesk.net/content/dam/autodesk/www/pdfs/effect-of-interface-orientation-in-laser-powder-bed-fusion.pdf#page=3) give an approximate elastic modulus of 80 GPa. Holding it fixed is another assumption.

The stress ceiling is a proxy. Interpolate the 1% strain-range midlife stresses from [Demeneghi et al., Tables 5–6](https://doi.org/10.1111/ffe.14526) in temperature, and try the tabulated values as a symmetric cap. This is an idealisation of their cyclic response. There is no independently identified yield surface here. Test first-cycle values and half the midlife values as separate sensitivities, including the effect of interpreting a tabulated stress as a full range.

|Full restraint, plastic range on loop 3|Midlife proxy|First-cycle proxy|Half cap|Mean expansion interpretation|
|---|---:|---:|---:|---:|
|Matched throat|0.421%|0.387%|0.542%|0.538%|
|Candidate throat|0.066%|0.027%|0.208%|0.118%|
|Candidate peak|0.100%|0.062%|0.241%|0.157%|

## A tensile creep check with a different material history

The hot point is compressed in this model. Applying a positive tensile rupture law to its absolute stress would erase that distinction. Instead, a **separate hypothetical transfer** pauses the mathematical return at 500 °C for one second under constant mechanical strain. It uses only tension in the 92 to 130 MPa span of the as-extruded tests. A dash indicates no eligible transfer. This invented duration lets us compare rates on a common scale.

[Loewenthal and Ellis, NASA/TM-2011-215493, Eq. 2 and Tables VI, XIX and XX](https://ntrs.nasa.gov/api/citations/20120001785/downloads/20120001785.pdf#page=48) report constant-load regressions for as-extruded material. Assuming those steady rates apply instantaneously during relaxation is unverified. With the fitted rate A σⁿ, integrate dσ/dt = −E A σⁿ at fixed strain and feed the relaxed stress and creep strain back into the return path. The time fraction integrates dt divided by the stress-dependent fitted rupture time. It is a diagnostic with no fatigue interaction rule.

|Full restraint, loop 3|Tensile stress change, MPa|Creep increment, microstrain|Rupture time fraction|
|---|---:|---:|---:|
|Matched throat|113.650 to 113.486|2.055|2.77e-05|
|Candidate throat|–|–|–|
|Candidate peak|–|–|–|

A separate check at the published run 40 condition, 650 °C and 35 MPa, gives 1.05e-07 per second and 122 hours from the regressions. Their logged residual errors correspond to factors of 1.73 and 1.66. They provide no scatter bound for a printed liner.

## Where the conversion to life breaks

[Demeneghi et al.](https://www.researchgate.net/publication/388010818_Effect_of_Surface_Finish_and_Temperature_on_Low_Cycle_Fatigue_Behavior_of_GRCop-42) report the following isothermal polished GRCop-42 observations. Each cell gives mean cycles to failure ± one standard deviation for three specimens. Headings are **total** strain range. Comparing a plastic range alone to these columns would be incorrect.

|Temperature|0.70%|1.00%|2.00%|
|---|---:|---:|---:|
|400 °C|2,468 ± 787|1,131 ± 175|237 ± 156|
|600 °C|2,290 ± 283|843 ± 160|244 ± 49|
|800 °C|1,793 ± 31|500 ± 6|163 ± 68|

At 600 °C and 0.70%, [NASA and Blue Origin, Table 6](https://ntrs.nasa.gov/api/citations/20220008606/downloads/GRCop42%20MP%20BO%20ACO%20Draft_final.pdf#page=29) report 3,491 cycles for one polished specimen. Their end point was half peak load or earlier fracture. Neither data set establishes time to a wall leak.

[Hannum and Price, NASA TP-1834](https://ntrs.nasa.gov/api/citations/19810011648/downloads/19810011648.pdf#page=20) observed continuing shape change before cracking in different copper liners. The point model cannot reproduce pressure-driven bulging, thinning, multiaxial restraint, crack growth or their feedback on heat flow. The real cycle, alloy state, surface flaws, stress relaxation and failure criterion are unknown. Repeating a closed strain loop or dividing a fitted rupture time by a guessed exposure cannot supply the missing firing count.

Rebuild with `python source/cycle.py` after the paired comparison and fixed-skin table. Each point carries its geometry hash in the numerical file.
