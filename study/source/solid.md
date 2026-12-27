# Three throat cuts and the shape that changed

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams is the comparison object. Its [embedded viewer](https://disco-media.tangle.tools/media/2c7379ed53ab96945c5031475aa7e086fda5d9416d53231c85d0c3d242d8001b.html?rules=3) supplies the rounded reference triangles via parent.py. Groove dimensions come from the commission and the redrawn search. Nominal widths are chords between parallel flanks, as in shape.js.

**The initial shape missed 37 of 40 locations.** A watertight surface had concealed an error in the guessed taper. Each measurement uses the first forward intersection of a radial ray with the inner face. Positions span the throat strip at 40 axial midpoints. The azimuth order is a fixed permutation of 40 angular midpoints, with index 17i modulo 40. Parent z is opposite to the coordinate in geometry.json.

| File | What it shows | Result |
|---|---|---|
| posted.3mf | The original study geometry, 6 of 96 pitches | 3/40 radial errors within 0.25 mm against copper part 2. Mean absolute miss 1.410 mm. Largest 2.842 mm. |
| reconstructed.3mf | A second cut with the sampled parent contour | 40/40 within 0.25 mm. Mean absolute miss 0.058 mm. Largest 0.156 mm. |
| redrawn.3mf | The search candidate, 6 of 128 pitches | Different geometry by design. No parent agreement claimed. |

The second cut uses 21 other angles at each sampled plane. They lie beyond the test strip. The fitting planes also avoid the 40 probe positions. We had already seen the discrepancy of the first version, so this is a repeat comparison against the same object. It checks inner radius alone. No agreement of groove shape, feed bores, junctions or hot copper follows from this check. The original thermal cases retain their original hash.

## What is in the files

Each solid is a single strip of copper from −38 to +38 mm. The top of every groove is open. Both wedge cuts bisect ribs. Flat ends and cut faces are triangles belonging to the same shell. The 96-pitch models span 22.5 degrees, the 128-pitch model 16.875 degrees. The selected span avoids estimating the geometry of count transitions. No casing, tree, welds, rough texture, or mating parts are present.

Read rib measurements in solids.json as arcs at floor radius. The thermal calculation instead flattens each pitch at the gas radius. These conventions make the rib numbers differ. Radial depth and transverse groove width are specified consistently. The curve between section vertices is faceted. The three files each embed their source geometry SHA-256 as 3MF Description metadata. Their separate byte hashes are in solids.json and reconstructed.json.

contour.json contains medians, ranges and individual inner radii in mm from the parent's copper parts 0–3. It spans 187 axial locations including the lower lip and the chamber at 21 directions from 25.37 to 325.37 degrees. It records the aperture inside the copper. Nickel parts 2216 and 2217 sit outside this surface and do not enter the ray fit. To avoid the boundary between adjoining rounded sections, the planes at 70 and 200 mm are offset by 0.00001 mm toward the chamber. The contour hash covers sorted JSON of unit, z and r. The other hashes use the parameter bytes, or Python JSON with sorted keys for computed parameter sets.

## Run and check

From source with Python 3.12 and NumPy 2.5.5, after search.py has made redrawn.json, run

```
python solid.py geometry.json --test
python sectors.py
python compare-sector.py
```

The last command reads the published model through parent.py. To use an already decoded public model, supply its engine.npz path as the argument. The standalone generator tests synthetic strips with open grooves and enclosed passages. It must reject a missing triangle, reversed winding and even a closed shell with the wrong input width.

The wrapper reopens each archive and checks one connected orientable shell, positive signed volume, triangular vertex links, correct cap and cut areas, and independently integrated volume. It measures dimensions at every input station and probes one groove along 41 axial locations against the generating parameters. These 41 checks are distinct from the 40 comparisons with the parent. The maximum relative volume discrepancies were 0.000231% posted, 0.000216% redrawn, and 0.000708% reconstructed, rounded up. A separate local read with Trimesh 4.12.2 and processing disabled found consistent winding, Euler characteristic 2 and watertight meshes for all three files.

The overlap screen checks pairs of triangles with no shared vertex, first by bounding boxes then separating axes including coplanar edge normals. No such intersections were detected. A synthetic crossing was caught. This test cannot exclude foldovers involving incident triangles or assess collisions against parts missing from these studies. A full engine fit check is still absent.
