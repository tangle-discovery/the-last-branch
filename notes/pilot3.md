# Agent tester | Portrait phone reader who likes games | v2

**First 30 seconds.** I kept the starting guess of 16. At 7 seconds I tapped “Break branches →”. At 15 seconds I tapped a metal fork. The count dropped from 32 to 30 and the temperature stayed at 968 K. The caption said the shared ring kept all 384 mouths connected. At 25 seconds I tapped “Leave two opposite”. With just two left, the display still read 968 K. That was the moment I wanted to play another round.

**What I learned.** Just after 30 seconds I tapped the circled “CUT”. One branch left meant 25% less flow and 1,145 K, over the 1,000 K limit. I reset and tried “Two together”. Those two showed 986 K, with a range of 973 to 1,010 K. The opposite pair showed 956 to 992 K. In this model the engine could lose 30 branches and keep the whole range below the limit if I chose the right pair.

**Would I stay?** Yes. I replayed to see whether the same number of branches in different places would change the outcome.

**Where I hesitated.** I could finish the challenge. My sticking point was scoring my guess. I guessed how many I could lose, but the result said “1 left.” I had to count back to the last safe move to see how far off I was.

**One change.** Put the last safe result beside my guess on the overheat screen. For this run, I’d show “You guessed 16. You lost 30 safely with two opposite. Cut 31 overheated the engine.”

## Test record

I found the supplied v2.gz.b64, decoded it with base64 -d and gzip -dc into play.html, and opened the local file offline in Chromium with --enable-unsafe-swiftshader. I chose a 390 × 844 CSS pixel touch viewport to stand in for a portrait phone. The size was guessed. I used only screenshots to choose taps. Times are rounded from the test clock starting at navigation. Values and interface wording came from the screenshots. The safe loss count is 32 minus 2. This is an agent test. Human reactions are not on file.
