[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams

# Which side feeds the grooves under a closed tip?

**The answer changed sides when I refined the mesh.** With tip 0 closed, the coarse calculation got nearly twice as much help from the left as from the right. On the second mesh the right supplied more, as the network predicts. I imposed the parent rate and all 24 mouth rates from the network. Only the split at the open cuts and the pressure needed to deliver those flows are independent checks.

The full network gives **0.15251 bar** of feed drop for the part inside this cut. The tighter coarse calculation gives 0.23668 bar, 55.2% higher. At 1,200 iterations on the next mesh the drop was **0.16344 bar**, 7.17% higher. The 10% check remains open. With the same settings, refinement changed the drop by 28.3% and the second mesh missed the mass threshold.

## What is connected

The 22.5° mesh covers the end of parent 16, the fork, both daughter passages 32 and 33, the open curved bore, a continuous slot and 24 separate short grooves. Daughter 32 ends blind before the ring. Daughter 33 supplies one jet. The entire fluid mesh is one connected region. The first trial passed checkMesh but an audit found two extra faces on one outlet. I fixed the selector and separated the inlet passage from the upstream groove stubs. The replacement has two faces per mouth on the smallest grid.

I ran the supplied Node code on the original inputs with mask -2, all 384 sites, anchored skin index 0 and K = 0.6. The closed tip has zero supply. Its sibling carries 0.381021 kg/s. The mouths take 0.570622 kg/s. The ring supplies the rest. The full system network loss is 86.008512 bar. Only the final 9 mm of axial parent span and its downstream sector enter this CFD test.

## The pressure check

Network static pressures halfway along arcs 377 and 17 are 432.35244883 and 432.35290929 bar. The left value is the reference. The first test imposed these directly with a uniform velocity profile. The right cut reversed and the left inflow rose from 0.325 to 0.759 kg/s between steps 300 and 1,200. I kept that failed run. For the next test I added a velocity head from the round bore area and each predicted arc mass to the static pressures and let the velocity profile adjust. Both the pressure convention and profile changed. At an inward face the solver subtracts the local velocity head from this total. It uses the supplied value directly at an outward face. Flow can cross one cut in both directions. This is a one way transfer.

| Run | Cells | Steps | Left / right inward kg/s | Feed drop bar | Largest residual | Mass error |
|---|---:|---:|---:|---:|---:|---:|
| Network | | | 0.07291 / 0.11669 | 0.15251 | | |
| A static | 16,785 | 1,200 | 0.75895 / −0.56850 | 0.27552 | 1.89e-2 | 1.48e-3 |
| B total | 16,785 | 1,200 | 0.12760 / 0.06201 | 0.22794 | 7.35e-5 | 4.25e-6 |
| D total, tighter | 16,785 | 2,000 | 0.12592 / 0.06369 | 0.23668 | 4.34e-5 | 1.17e-8 |
| C total | 128,077 | 1,200 | 0.07461 / 0.11499 | 0.16344 | 3.91e-3 | 6.63e-6 |

The residual column takes the largest initial residual in the final SIMPLE step across pressure, three velocity components, k and omega. Mass error divides absolute net signed boundary flux by total mouth flow. D's feed drop changed from 0.2366775 to 0.2366766 bar over the last 500 steps. It passed a 1e-6 mass check, yet changing solver settings from B to D shifted the answer. Small drift alone cannot establish convergence.

B and C share settings and iteration count. Between steps 900 and 1,200 the C drop fell from 0.16447 to 0.16344 bar. At the final write 152 of 499 left faces and 104 of 499 right faces still carried outward flow even though both net flows were inward. The result depends on how the cuts handle that exchange.

The feed comparison uses flux weighted static pressure at the parent plane and volume weighted static pressure in one pitch of the circular bore at site 12. The network sum is 0.000304 bar of parent friction plus 0.152207 bar of daughter friction, fork and mixing. Moving the D sample one pitch each way gives drops of 0.27005 and 0.23139 bar. Including the parent velocity head gives 0.27108 bar to the central static sample. On C the adjacent samples give 0.18788 and 0.15943 bar. A single network node cannot describe the pressure variation around the jet.

**A different question is what the whole cut costs.** In D, summing pressure work over the parent, both cuts and all mouths gives a static equivalent of 1.13787 bar. Including mean velocity head on each face gives 0.63197 bar. On C the two figures were 1.04757 and 0.54128 bar. Each sum uses minus outward mass times pressure divided by the mouth mass flow. The network equivalent from the same cut to the slot is 0.107657 bar. Its edge and boundary sums agree within 1e-12 bar. CFD includes the turn, contraction and short groove stubs beyond the network slot. The extra loss cannot all be assigned to the fork.

## When one jet carries sixteen shares

With only tips 1 and 3 open around the full ring, just tip 1 lies inside the section. Its 4.565 kg/s is exactly sixteen nominal shares. The same network calculation gives 21.892 bar from the parent to that ring node. The cut pressures now drive net exports. With fixed static pressure on both cuts, the left cut reversed and the feed drop climbed from 32.44 to 47.12 bar over steps 400 to 1,600. I rejected that result.

I then kept those static pressures on outgoing faces and subtracted a velocity head on faces with inward flow. The feed drop changed from 32.59899 to 32.59902 bar over steps 1,800 to 2,400. Its last residual maximum was 2.14e-5 and mass error was 1.25e-8. On 16,785 cells the drop was 32.599 bar, **48.9% above the network**. The left and right exports were 1.779 and 2.213 kg/s. The network expected 3.836 and 0.155 kg/s. Even a settled local loss can come with a very different split. The most extreme extra check, mask 2 with only tip 1 open, also drifted under static cuts. See the record.

## Grid shortfall

| Requested | Actual cells | SST steps | Solver CPU s | Largest residual | Mass error |
|---|---:|---:|---:|---:|---:|
| 0.9 million | 904,909 | 4 | 53.13 | 0.387 | 0.0447 |
| 3 million | 3,074,495 | 2 | 97.06 | 0.562 | 0.00166 |
| 10 million | 10,014,823 counted in mask | none | not on file | not on file | not on file |

Both startup meshes passed checkMesh as a single region. Solver wall times were 66.11 and 98.55 s. Peak child RSS was 1,330,288 and 3,991,092 KiB. I stopped at a count for the largest grid under the 16 GiB sandbox limit. Its memory use is unknown.

The 16,785 cell grid has one cell across a groove. The 128,077 cell grid has two. The wall diagnostic failed. A k based estimate in run D has median y+ about 585. The internal flux check near z 434 mm found 0.38102052 kg/s in the live branch and 1.5e-10 kg/s in the capped one. This checks the connection only.


No converged result on 0.9, 3 or 10 million cells. Grid uncertainty, measured wall resolution, two way coupling, thermal effects and validation are open. Shapes are stepped approximations. Slot placement and the closure are guessed. The separate sectorflow-record.md gives origins, hashes, numerical choices and saved field checks.


## What changed in the game

Earlier results varied only the heat law and fork coefficient. The equal-flow discrepancy in this test warranted a third perturbation. With fork coefficient 0.6, multiply the final daughter resistance by 1.85. This chosen factor covers both 1.552 and 1.489, including the neighbouring coarse tap 0.27005 / 0.15251. It has no probability meaning. The game's band is the envelope of this and the original scenarios. The opposite pair's upper value changes from 992 to 1,013 K. The single tip's upper value changes from 1,232 to 1,291 K, outside methane property coverage. The correction does not establish the cut flow split or bound all errors.

See source/sector for the deck and audit. The input parameter SHA-256 is 11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b. This is a separate agent's calculation using the supplied network, with our envelope applied afterwards. The reduced bore trial in jet.md preceded this sector.

For two reproducible boundary exchanges see [one closed](source/sector/closed.json) and [sixteen shares](source/sector/sixteen.json). They preserve the original nominal coefficients with the revised solver's optional perturbation off. The network populates every mouth and signs the flow across each cut. The JSON includes hashes of the inputs and generator.
