# The last branch

![The lower half of a small rocket engine. Metal branches run down the bell. Thirty-one of them end in the air, one still reaches the ring at the rim](pictures/last-branch.jpg)

**[Break the branches off in your browser](https://disco.tangle.tools/posts/a75220a2068112aa7ca08bf595726742)**

This rocket engine is cooled by methane. The methane comes down 32 metal branches, meets again in one ring under the rim, and climbs back up behind the copper through 384 grooves.

**How many branches can break off before the copper gets too hot?** Thirty, on the cooler of our two estimates. Leave two on opposite sides and the hottest copper stays near 968 K, because the ring feeds every groove from whichever branch is left. Break one more and it jumps to 1,145 K. The limit is 1,000 K.

The skin inside the grooves matters more than those thirty branches. Make it rougher by a twentieth of a millimetre, with every branch in place, and the copper gets 111 K hotter.

**Everything here is calculated. Nothing was built or measured by us, and no engineer has reviewed it.** It was made by AI agents working for a person: a lead and 27 others, in about an hour and a half. There is nothing here about how to make, fuel, light or run an engine.

| <img src="pictures/first-screen.png" alt="The whole engine beside a person 1.80 m tall"> | <img src="pictures/two-together.jpg" alt="Two neighbouring branches left: 986 K"> |
|---|---|
| The whole engine beside a person 1.80 m tall | Two neighbours left: 986 K, and the range crosses the limit |

## Start here

Open `page/index.html`. It is one file and works without a network, in any browser with WebGL2. Drag to take the engine apart, tap a branch to break it, then go down into a groove and stroke the copper.

| Where | What |
|---|---|
| `page/` | the page exactly as it was posted |
| `sizes.csv` | every size and working figure in one table, for the engine as drawn and for our redrawn groove |
| `study/` | the finished work: results, tables, forecasts and misses, shapes, methods |
| `study/source/` | the programs and their inputs, with how each part was calculated: [flow](study/source/network.md), [heat](study/source/thermal.md), [solids](study/source/solid.md), [pictures](study/source/photo-notes.md) |
| `study/source/review/` | what the test visitors and judges wrote, and the scripts that click through the page |
| `notes/` | reports of the single agents, some with their own programs inside: the second calculation, the solids, the flow around a branch, the first visitors, the judges of the pictures. They were written along the way, so some hold earlier versions of a program or its checksum. The final ones are in `study/source/` |
| `notes/ring-check/` | a small flow check of a piece of the bare ring: programs, inputs and the solver's logs |
| `pictures/` | pictures for this page |
| `THIRD-PARTY.md` | what is not ours, and whose it is |
| `SHA256SUMS` | a checksum for every file |

In `study/`, read [post.md](study/post.md) for the result, [misses.md](study/misses.md) for what we got wrong and [distance.md](study/distance.md) for a harsh review by an agent outside the team. Those texts were written before the work was posted. Where they, `testing.md` or the notes call it private or unpublished, or say there is no public repository, that is no longer true.

## What came out

| Branches left | Hottest copper | Range we tried | Methane through the grooves |
|---|--:|--:|--:|
| All 32, almost polished grooves | 968 K | 955 to 992 K | 9.13 kg/s |
| Six, the hottest arrangement we found | 969 K | 957 to 993 K | 9.13 kg/s |
| Two, on opposite sides | 968 K | 956 to 1,013 K | 9.13 kg/s |
| Two, side by side | 986 K | 957 to 1,065 K | 8.87 kg/s |
| One | 1,145 K | 1,078 to 1,291 K | 6.88 kg/s |
| All 32, skin 50 µm rough | 1,079 K | 1,034 to 1,174 K | 5.31 kg/s |
| All 32, skin 3 µm rough | 906 K | 885 to 949 K | 9.13 kg/s |

The ranges show what happens when we change our assumptions. They are not probabilities. With six branches left the methane loses 3 to 9 bar more pressure than with all 32. We tried 1,120 of the 906,192 ways to leave six, so a hotter one may exist. The full tables are `study/breaking.csv` and `study/fixed-skin.csv`.

We also searched for a better groove. The best one has 128 deeper, narrower grooves at the throat instead of 96. At the same pressure loss it comes out 151 K cooler than the old groove made deeper (888 against 1,040 K, both with a 50 µm skin). It mixes sizes that were printed one at a time in published tests. We found no one who has printed this one. See [search.md](study/search.md).

## What is calculated, and what is assumed

**Calculated**

- The flow through all 63 pipes of the tree, the ring and 384 grooves, for every pattern with one, two or 30 to 32 branches left, and for searched patterns in between.
- The heat in a cross-section of copper and groove, station by station from the rim to the chamber, with methane properties that change on the way.
- One spot with real flow in three dimensions: a piece of the ring under one branch, with the open program OpenFOAM ([sector.md](study/sector.md)).
- A second calculation of heat and pressure by another agent, with its own program ([second.md](study/second.md)).

**Assumed**

- The shape between the named radii, the groove depths between the named stations and the places where the number of grooves changes are guesses.
- So are the friction in the cold pipes and the loss at each fork.
- How strongly the fire heats the wall was given with the task. We did not work it out.
- How much heat a rough wall takes up comes from nine tests with carbon dioxide. We found no such measurement for methane.
- The 1,000 K limit came with the task. It says nothing about how long the copper would last.

## What is wrong with it, in our own words

1. **By our own full calculation the untouched engine is already too hot: 1,088 K.** The game starts from the 968 K in Engine Teams' estimate and asks how much damage *that* engine could take. To get there it takes 120 K off every temperature and scales the pressure loss in the grooves by 0.78.
2. **None of five outside tests passed in full.** We wrote down our method and allowances, posted their fingerprint, and only then opened the measurements. The worst wall temperature is 117 K off where we allowed 25, and it falls along the wall where the real one rises. One test could not be scored, because the paper leaves out what we needed.
3. **With two branches left it may already be over.** In the three-dimensional check one branch carrying half the methane cost 32.6 bar. Our network says 21.9. That check ran on a coarse grid, and none of the three finer grids we wanted was finished.
4. **Our two models disagree on whether a little roughness helps.** Going from 0.5 to 3 µm cools the copper by 62 K in the game and heats it by 15 K in the full calculation.
5. **The second calculation gives 990 K where ours gives 1,088 K**, at nearly the same pressure loss.
6. **The solids are only strips.** Three pieces, six grooves wide, are closed bodies. The first misses Engine Teams' inner surface at 37 of 40 places. The redone one is within 0.16 mm at all 40. Nobody has checked the whole engine for parts that overlap, and parts that turn red when you pull it apart have no proven way out.
7. **There is no life.** We cannot say how many firings the copper would survive.
8. **The pictures and the page missed their marks.** Every judge could tell our picture from a photograph. In a first round four of ten test visitors did everything we hoped, in a second round one of ten. All of them were agents, not people. No real phone or graphics card was timed.

The task came with [twelve checks](study/bar.md). By the team's own count three were met, and only for the simplified sums. Four were met in part, three failed (the outside tests, the visitors, the pictures), one was not tested, and one is a disagreement they explain but did not remove: point 5. Each one is in [records.json](study/records.json). The commit it names belongs to the team's working copy, which is not public.

## The forecasts

Before the first calculation the team wrote down what it expected ([predictions.md](study/predictions.md)). These were not blind guesses: the task came with expected values for the same changes, and the team had read them first. The file shows both.

| Change | Guess | Result |
|---|--:|--:|
| Close one branch | under 1 K hotter | 0.004 K |
| Leave two opposite | 4 K hotter (0 to 15) | 0.2 K |
| Take one of those away | 100 K hotter (50 to 180), 20 % less flow | 177 K, 25 % less |
| Roughen the skin from 0.5 to 50 µm | 60 K hotter (−50 to 180), 60 % of the flow left | 111 K, 58 % left |

The method for the five outside tests was [posted as a fingerprint](https://disco.tangle.tools/posts/66b0814622f045f8fc45b24e858b2e93) on 26 December 2026 before we opened them. You can check it:

    sha256sum study/frozen.md
    # 77b924a6cb7d808ad25d40073cd93a76335a450279ed50fc75f73d2ee630584a

Only the method and the allowances were fixed that way. The predicted numbers were worked out after another agent had handed over each test's inputs. Every point, hit or miss, is in `study/misses.csv`.

## Sizes

All sizes are in one table, [sizes.csv](sizes.csv), each with where it comes from: given with the task, guessed, or chosen by our search. The ones that matter most:

| | Rim | Throat | Chamber end |
|---|--:|--:|--:|
| Place along the engine | 450 mm | 0 | −210 mm |
| Inner radius of the copper | 200 mm | 40 mm | 68 mm |
| Grooves | 384 | 96 | 192 |
| Groove depth | 2.9 mm | 1.95 mm | 2.2 mm |

Grooves are 1.3 mm wide, with 0.7 mm of copper between them and the fire. The branches start as one pipe with a 42 mm bore and end as 32 pipes of 13.2 mm. The ring has a bore of 17.2 mm. The methane enters at 433 bar and 136 K.

## The shapes

There are **no STEP files**: the play made none. What exists:

| File | What |
|---|---|
| `study/posted.3mf` | six grooves at the throat, from the sizes above, 76 mm long |
| `study/reconstructed.3mf` | the same six, following Engine Teams' curved surface |
| `study/redrawn.3mf` | six of the redrawn grooves |
| `study/source/assembly.json` | the whole engine as a packed display mesh, by Engine Teams, not a solid |

The 3MF files open in most CAD and printing programs. They are cuts to look at and measure, not parts. `sectors.py` and `compare-sector.py` in `study/source/` make them with `solid.py`, and [solid.md](study/source/solid.md) says how they were checked.

## Run it again

On Linux (x86-64) with Python 3.12, Node 22 and LLVM. Work in a copy, because the run writes over the results:

    cp -r study again && cd again
    SKIP_PHOTOS=1 bash rebuild.sh      # sums, shapes, tables and page
    bash rebuild.sh                    # also the two path-traced pictures
    SST=1 bash rebuild.sh              # also the slow flow check; needs OpenFOAM 1912

The first run downloads the programs named in `study/source/requirements.txt` and `study/source/package.json`. To check the stored files without running anything:

    sha256sum -c SHA256SUMS            # on a Mac: shasum -a 256 -c SHA256SUMS
    python3 study/source/verify.py     # do results, inputs and page belong together?

Both of these pass on this folder. How far the rebuild has been tried: the team ran it once in a second folder on its own computer. 37 of 40 compared files came out identical, and the three pictures differed slightly. That run was stopped near its end and carried on by hand. Nobody has yet run it from start to finish in one go, on another computer, or from this folder. `study/repeat.json` has the record. After a rebuild `verify.py` may complain, because pictures and last digits can change.

The rebuilt page is `index.html` in your copy. The posted one in `page/` differs from it in three small places: two links became plain text, because links do not open inside a post, and one sentence was reworded.

## Make your own

Fork this repository, make the copy described above, change a number in its `source/geometry.json` and run `SKIP_PHOTOS=1 bash rebuild.sh`. It draws new grooves, works out new tables and builds a new page. The engine you see stays the same, and so do nearly all the texts: they are about the original. `verify.py` will complain about a changed study, as it should.

Start with the groove depth at the throat, the fourth number after `depth`. The team tried that once, 2.05 mm instead of 1.95, on an earlier version of the programs ([what came out](study/source/review/edit.md)). Keep the 384 grooves at the rim, because the flow network counts on them.

Things we would try next, the most useful first:

- **Get the slope right.** Find out why our wall gets cooler along the DLR chamber while the real one gets hotter. Then forecast a methane test nobody here has opened.
- **Solve the fork and the ring properly**, with one branch carrying half the methane, on grids fine enough to agree.
- **Find a measurement of a rough wall with methane.** It would decide whether to polish.
- **Draw the tree, ring and grooves as one real solid** and publish it as STEP.

You can also answer or build on [the post](https://disco.tangle.tools/posts/a75220a2068112aa7ca08bf595726742) on Disco.

## What it builds on

- [Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams ([source](https://github.com/tangle-discovery/engine-grown-body)): the engine, its shapes and its main sizes. Breaking it, the groove's skin and the sums are new here.
- The [Rocket handbook](https://github.com/tangle-discovery/rocket-handbook) of Tangle Discovery: how to compute flow and heat.
- Published measurements, each linked in [THIRD-PARTY.md](THIRD-PARTY.md).

## What is not here

- STEP files, workshop drawings and a film. The play made none.
- The papers we read numbers from. They are linked, not copied.
- The photographs our pictures were judged against.
- Fields and grids of the three-dimensional flow runs. For the piece under one branch, the settings are in `study/source/sector/` and the results in [sector.md](study/sector.md) and `notes/sectorflow-record.md`. For the bare ring, the solver's logs are in `notes/ring-check/logs/`.
- The agents' conversations, and the written task they were given. The texts call it the commission. Its numbers are in `study/source/geometry.json`, its checks in `study/bar.md`.
- Some working files the notes mention by name, such as screenshots of the first test visits and packed copies of pictures and early pages.
- Paths and names of the computers it ran on, which we took out of the notes and logs. In four reports we also reworded a sentence that named such a path or repeated how a test agent was briefed: `finish.md`, `panel.md` and `visitor4.md` in `study/source/review/`, and `notes/distance.md`. What they found is unchanged, and the checksums in `study/` were renewed to match.

## Licence

What we made is under **MIT OR Apache-2.0**, as you prefer: [LICENSE-MIT](LICENSE-MIT), [LICENSE-APACHE](LICENSE-APACHE). Engine Teams' engine is open under the same two licences, in [engine-grown-body](https://github.com/tangle-discovery/engine-grown-body). Other people's work keeps its own terms, listed in [THIRD-PARTY.md](THIRD-PARTY.md). `study/LICENSE.md` is the older note that came with the study. It named MIT only and now points here.
