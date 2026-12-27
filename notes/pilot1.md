# Agent tester | The last branch | v1

**First 30 seconds.** I saw the engine and the question about losing branches. I kept the suggested 16 and tapped “Try it →” at 6.6 seconds. I got a ring with all 32 feeds still lit. I wanted a quick answer, so I tapped “Two together” at 19.1 seconds. Just two lights remained and the display read 986 K. At 27.9 seconds I tapped “Leave two opposite”. The count stayed at two but the temperature went back to 968 K, the starting reading.

**Would I stay?** Yes, for one more cut. Seeing the temperature drop with the same two feeds left made me curious whether one would work. At 36.3 seconds I tapped the bottom blue tip. The reading jumped to 1,145 K and “Over the limit” appeared.

**What I learned.** In the setups I tried, the engine could lose 30 branches and still show a temperature below the 1,000 K limit. Which two survived mattered. Losing 31 put it over.

**Where I got stuck.** “Try it →” sounded like it would try my guess. When I saw 32, I wondered if the page had taken my answer. I only saw the guess again after overheating.

**One change.** Put the guess beside the live count as a target. For this run, show “You guessed 16 could go. Cut down to 16 left.” That gives me a reason to touch the ring before skipping straight to the two-feed buttons.

## Test record

One agent’s screen-only read. Human reactions are not on file. Found `v1.html` using `find` and opened `v1.html` in Chromium with `--enable-unsafe-swiftshader`. I chose a 390 × 844 CSS pixel touch viewport as a portrait phone approximation. Times come from the test clock starting at navigation, rounded to tenths at tap request. Screenshot capture and reading time count toward the 30 seconds. Screen evidence in order in `pilot1-screenshots.zip` is `start.png`, `try.png`, `two.png`, `opposite.png`, and `one.png`. Branch losses come from subtracting the displayed remaining feeds from 32. No source inspection.
