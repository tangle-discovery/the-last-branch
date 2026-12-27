# What happens beneath the lip

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams is the starting point. Its symmetry is a useful first check. The detail that changes the answer is the common ring. A sealed branch can have zero flow while the grooves beneath it still receive almost their full share. The ring lets neighbours supply them from either side. The penalty depends on which branches share a parent, as well as the distance between the two surviving tips.

## What was solved

Run `node check-network.js` for the pressure audit and `node curves.js` for the breaking curves after generating the thermal table. Each run reads geometry.json. The latter stops if the hash of the parameter file differs from the table. Browser functions are identical to the offline ones.

The cold leg is a directed binary tree of 63 edges. The path lengths are the lengths of the 32 straight segments per edge from `shape.js`, whose bend path, first supply length and radial offset are guessed. Symmetry permits measuring one path per level. Block a parent by closing every tip below it. No external spill is included. Bit i, least significant first, leaves tip i open. All zero disconnects the supply and has no steady thermal estimate.

The closed ring is periodic. There are 32 feed sites on a radius of exit radius plus 10 mm, a guessed centreline offset shared with the picture. At full resolution each feed covers 12 ring intervals, one outlet per interval. The live reduction may lump 12 parallel mouths at one pressure. At either resolution mass may go in either direction on every arc. The 10 mm slot is represented by area equal to width times arc length. No jets, recirculating flow or local expansion recovery are resolved. All lip outlets use the same representative path through the further groove mergers.

## Equations and origin

The dimensions and the boundary values come from the commission. CoolProp 8.1.0 gives 427.3039524949241 kg/m³ from `PropsSI('D','T',136,'P',433e5,'Methane')`. This value is held fixed through the cold feed. The pressure drop for signed mass flow m is

    p = (f L/D + K) m |m| / (2 ρ A² × 100000) bar

with SI dimensions. This is Darcy–Weisbach plus local losses. f = 0.015 on the cold pipes and ring is a guess. K = 0.6 per daughter, based on daughter velocity, and alternatives 0.3 and 1 come from the commission as guesses. An additional velocity head at each twig exit and one through the slot are guesses. The root has no fork loss. These assumptions need a split-dependent experiment. No published test of this full tree at this speed is on file. No three-dimensional manifold validation enters these numbers.

At ring site i the outgoing mass equals bᵢ + aᵢ₋₁ − aᵢ where b is the tip supply and a is clockwise arc flow. Each upstream tree edge carries the sum of descendant supplies. Minimising

    Σ_edges ∫₀ᵐ p(x) dx − (433 − 308) Σᵢ bᵢ

balances pressure around loops and along every open path. It is convex for increasing pressure laws. Newton steps use a dense symmetric elimination with backtracking. The 1e-9 diagonal regularisation in the *step* handles the zero derivative at zero circulation. Convergence uses the original pressure residual below 1e-9 bar. First impose the nominal demand of 9.13 kg/s by a common multiplier. If its required pressure exceeds the budget, solve again without that equality at fixed available head. For a purely quadratic test this second solution follows exactly by square-root scaling. Spare pressure is left downstream. This is a demand cap assumption, not a pump curve.

`evaluate.js` replaces the quadratic jacket test law with monotone cubic Hermite interpolation of each outlet’s loss against share of nominal mass. The analytic primitive and derivative enter the optimisation. Beyond table ends the pressure continues quadratically and temperature is clamped to the nearest endpoint. Outside 0.5 to 1.05 share the estimate is marked invalid. The largest interpolated bulk temperature also flags property extrapolation above 625 K, even when this occurs downstream of the peak. The table's temperature decreases with local share. The least-fed mouth sets the indicated peak. No thermal conduction between distant circumferential sectors is represented.

Raw mode uses the computed table. Anchored mode uses the *same* fixed temperature offset and jacket loss multiplier for every case. At nominal share and 0.5 μm the offset is 968 K minus the raw peak. The multiplier is (86 bar minus whole-tree cold loss at K = 0.6) divided by raw jacket loss. Cold loss for this adjustment is evaluated on the 32-site ring. Refining the ring gives a small baseline difference. Anchoring spends both reference values and cannot confirm them. Bands in `evaluate` vary the heat exponent at a specified K. The CSV envelopes those bands over K of 0.3, 0.6 and 1 on the same mask. These are sensitivity ranges. They do not cover structural error, real surface variation or unknown jet loss.

## Reading the curves

Each pair holds the coolest and hottest choices found for a fixed number of open tips, ordered by the central estimate. The masks need not be nested as the count changes. The CSV prints how many distinct patterns were covered, counting the exact reflection and half-turn symmetries of the hydraulic graph. All 384 mouths are solved separately for finalists.

* At one, two and 30 to 32 open tips the search is exhaustive at full resolution.
* At three and 29 it is exhaustive on the grouped ring. The eight most extreme symmetry classes on either side advance to full resolution.
* At intermediate counts the starts are rotated clusters, equal angular spacings, binary bit-reversed spacings and 32 seeded random sets. At each end search all single exchanges around the best current choice for at most four rounds. The same finalist rule applies. A better arrangement elsewhere is possible.

Near ties can change rank with spatial grouping or thermal interpolation. The CSV includes the coarse result for the actual winning mask and the numerical residuals. Geometric symmetry here does not imply identical behaviour in a real three-dimensional junction.

Method background comes from the pinned [flow handbook, sections 3, 9 and 14](https://github.com/tangle-discovery/rocket-handbook/blob/5be7fa5/handbook/flow-and-fire.md), the [methane property model](https://coolprop.org/fluid_properties/fluids/Methane.html) and the [PCHIP interpolation definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.PchipInterpolator.html). Network optimisation and the search are original calculations. All details not identified as supplied or calculated are assumptions.

## Files and checks

From the source directory with a current table, run these three commands.

    node check-network.js > ../network-checks.json
    node curves.js
    node fixed-skin.js

The audit reconstructs pressure from every supply path, the slot, individual mouths and every ring arc. It also compares total dissipated hydraulic power with pressure loss times volumetric inflow at the fixed density. For tabulated cases a separate Hermite basis on the uniformly spaced shares reconstructs local pressure without the solver's primitive. Its scalar quadratic cases, including the examples at 83 bar, are verification inputs only. The extra CSV covers the complete tree at each tabulated skin for both anchored and raw cases. Compare the raw values with the separate redraw study. A true value in the column named valid covers the share domain only. The property flag addresses the separate methane temperature limit. A band case is in-domain only if both checks pass.

The two-survivor results changed the interpretation. The opposite pair can keep the full mass cap in the anchored model while two siblings cannot, and the sibling temperature envelope crosses the limit. Neither pair settles the behaviour of a real junction. Removing the anchoring instead puts the open reference above the limit. That discrepancy is larger than the calculated gain from distributing the last two feeds.

## Why the second surviving branch is now uncertain

The sector study in sector.md found a large excess loss for a sixteen-share jet. The CSVs and game include a fourth hydraulic case in addition to fork coefficients 0.3, 0.6 and 1.0. With 0.6 held fixed, multiply all final daughter resistances by 1.85. This stress test spans the roughly 49% excess for that jet and the 55% excess at the smaller flow on the coarse mesh at equal mass rate. It covers the adjacent tap's 77% difference too. These are separate scenarios. They do not cover all combinations, reverse flows at a cut or numerical uncertainty in the jet. The choice precedes no blind test and never changes frozen.md. With all 32 open, this perturbation still leaves the cap in force at 0.5 µm. With two opposite tips it allows an upper estimate of 1,013 K. With one it lifts that estimate to 1,291 K, outside the property range. The nominal estimates remain unchanged. Consult all_band_cases_in_domain before interpreting the span.
