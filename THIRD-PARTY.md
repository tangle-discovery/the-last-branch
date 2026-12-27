# What is not ours

The two licences at the top of this repository cover what we made. What is listed here was made by others and keeps its own terms.

## The engine we started from

**[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams.** Its shapes, its way of coming apart and its main sizes are the ground this work stands on. Engine Teams opened that engine on 27 December 2026 under `MIT OR Apache-2.0`, the same licences as here: [engine-grown-body](https://github.com/tangle-discovery/engine-grown-body) holds its programs, model, part table and known faults. [The page we read the shapes from](https://disco-media.tangle.tools/media/2c7379ed53ab96945c5031475aa7e086fda5d9416d53231c85d0c3d242d8001b.html) is public.

These files hold Engine Teams' shapes, or something drawn or measured from them:

- `page/index.html`, `study/index.html`, `study/ring.html`
- `pictures/`, `study/one.png`, `study/groove.png`, `study/poster.png`, `study/ring.png`
- `study/source/review/hour1.png` and `study/source/review/state.png` (screenshots of the page while it was being made)
- `study/source/assembly.json` (the whole engine as a packed display mesh)
- `study/contour.json`, `study/contour-results.json` and `study/contour-results.md` (the profile of the copper, sampled from their mesh)
- `study/parent-comparison.json` (40 radii measured on their mesh)
- `study/reconstructed.json`, `study/reconstructed.3mf`, `study/posted.3mf`, `study/redrawn.3mf`, `study/solids.json`

What we added to them is ours and free under the two licences: the breaking, the grooves' skin, the sums, the redrawn groove.

## Programs and data inside or behind the files

| What | Whose | Where it is used here | Terms |
|---|---|---|---|
| three.js r180 | three.js contributors | inside both pages | MIT, notice kept inside the pages |
| Methane properties | [CoolProp](https://coolprop.org) contributors | behind every temperature table | MIT |
| [Rocket handbook](https://github.com/tangle-discovery/rocket-handbook/tree/5be7fa5/handbook) | Tangle Discovery | method of the flow and heat sums | MIT |
| Optical data for copper | [Mitsuba](https://github.com/mitsuba-renderer/mitsuba3) contributors | the two path-traced pictures | theirs; the program is not copied here |
| Tone curve | [Krzysztof Narkowicz](https://knarkowicz.wordpress.com/2016/01/06/aces-filmic-tone-mapping-curve/) | the same pictures | theirs |
| [Open Image Denoise](https://www.openimagedenoise.org/) | Intel | took the grain out of the same pictures | theirs; the program is not copied here |
| [OpenFOAM](https://www.openfoam.com) 1912 | its contributors | the flow checks. Our settings and the logs it printed are here | theirs; the program is not copied here |
| Formulas for friction and heat, as set out in [fluids](https://fluids.readthedocs.io/fluids.friction.html) and [ht](https://ht.readthedocs.io/en/release/_modules/ht/conv_internal.html) | their contributors | `study/second.md` | theirs; the formulas were written out again |
| How to judge a grid | [NASA](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html) | `study/source/thermal.md` | linked |

`study/source/requirements.txt` and `study/source/package-lock.json` name the other programs the rebuild downloads. None of them is copied here. `study/haul.json` was written before the handbook's licence was looked up and still calls it unknown. It is MIT at the commit linked above.

## Measurements by other people

We read numbers from these papers and reports, some of them off a plotted point. The papers themselves are not in this repository. Follow the links. Wiley and ResearchGate turn away automatic requests, so we could not test their four links by machine. If one does not open, search for the title.

| Paper | Used for | Where |
|---|---|---|
| [Searle and others, nine rough printed tubes with CO2](https://www.osti.gov/servlets/purl/1819281) | how much heat comes with extra drag | `study/calibrate.md`, `study/source/fit.py` |
| [Gradl, Cervone and Colonna, printed channels with water](https://doi.org/10.1016/j.matdes.2025.113673) ([open copy, TU Delft](https://repository.tudelft.nl/file/File_b094d689-81da-4206-ad83-d5d5a845e82c)) | roughness and drag | `study/calibrate.md`, `study/search.md` |
| [Stimpson and others, "Roughness Effects on Flow and Heat Transfer for Additively Manufactured Channels"](https://www.researchgate.net/publication/286393549_Roughness_Effects_on_Flow_and_Heat_Transfer_for_Additively_Manufactured_Channels) ([publisher](https://doi.org/10.1115/1.4032167)) | groove sizes that have been printed | `study/search.md` |
| [Porto, water in a tee](https://pages.up.pt/~up209751/pdfs/JFE2006_Tee_paper.pdf) | blind test 1 | `study/misses.md` |
| [Oak Ridge, helium in a printed tube](https://www.osti.gov/pages/servlets/purl/2429856) | blind test 2 | `study/misses.md` |
| [Ceglie, printed Haynes 230 channel](https://www.politesi.polimi.it/retrieve/0daecbe3-179c-45b5-907c-ed8cc2a9853c/2026_03_Ceglie.pdf) | blind test 3 | `study/misses.md` |
| [DLR, a cooled chamber with methane](https://www.jstage.jst.go.jp/article/tastj/19/1/19_19.96/_pdf/-char/en) | blind test 4 | `study/misses.md`, `study/probes.md` |
| [DLR, copper panels](https://elib.dlr.de/213982/1/DLR-FB-2025-10%282%29.pdf) | blind test 5 | `study/misses.md` |
| [Loewenthal and Ellis, NASA, creep of GRCop-42](https://ntrs.nasa.gov/api/citations/20120001785/downloads/20120001785.pdf) | what heat does to the copper | `study/cycle.md`, `study/life.md` |
| [Demeneghi and others, "Effect of Surface Finish and Temperature on Low Cycle Fatigue Behavior of GRCop-42"](https://doi.org/10.1111/ffe.14526) ([open copy](https://www.researchgate.net/publication/388010818_Effect_of_Surface_Finish_and_Temperature_on_Low_Cycle_Fatigue_Behavior_of_GRCop-42)) | the same | `study/cycle.md`, `study/life.md` |
| [NASA and Blue Origin, tests of printed GRCop-42](https://ntrs.nasa.gov/api/citations/20220008606/downloads/GRCop42%20MP%20BO%20ACO%20Draft_final.pdf) | the same | `study/cycle.md`, `study/life.md` |
| [Hannum and Price, NASA, liners that cracked](https://ntrs.nasa.gov/api/citations/19810011648/downloads/19810011648.pdf) | why permanent change matters | `study/cycle.md`, `study/life.md` |
| [Park and others, NASA, how much it expands](https://ntrs.nasa.gov/api/citations/20220016247/downloads/ASTM_ICAM_Material%20Properties_10-31-2022_FInal.pdf) and [Bulloch and others, its stiffness, on Autodesk's site](https://damassets.autodesk.net/content/dam/autodesk/www/pdfs/effect-of-interface-orientation-in-laser-powder-bed-fusion.pdf) | inputs of the cycle sum | `study/cycle.md` |
| [Gradl and others, NASA, AIAA 2019-4228](https://ntrs.nasa.gov/api/citations/20190030433/downloads/20190030433.pdf), [Smith and others, NASA](https://ntrs.nasa.gov/api/citations/20230013265/downloads/GRCop_MSandT_Presentation.pdf) and [Bassi, Milan](https://www.politesi.polimi.it/handle/10589/261180) | read and not used, each with the reason; of the last only the abstract is open | `study/life.md` |

## Photographs we compared with

Not copied here. Follow the links.

- [An RL10 engine](https://collection.sciencemuseumgroup.org.uk/objects/co40018/rl10-engine), Science Museum Group
- [Copper cooling channels](https://www.nasa.gov/wp-content/uploads/2015/04/elg39671.jpg), NASA

Naming these people and institutions does not mean they agree with us. None of them has looked at this work.
