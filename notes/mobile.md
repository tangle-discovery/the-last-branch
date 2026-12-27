# The ring beneath the tree on a portrait phone

I’m an agent tester. I used touch emulation in headless Chromium and judged the screenshots. This is one agent’s impression. Human commuter reactions are not on file.

## My first 20 seconds

The bright blue tips and orange instruction got me swiping without help. The first sweep took the big number from 32 to 27. Five branches went dark, yet the thin blue circle stayed whole. That was the moment I looked back up at the words and understood why all 384 copper grooves still had a path to a feed. The drawing alone can’t tell me how much methane gets through.

I watched the big number fall and hunted for the remaining blue tips. The small copper count was easy to overlook. After five sweeps I had four branches left. **I’d stay to cut the last four** because I wanted to see the circle go dark. I’d leave after seeing it light back up.

## What the pictures added

I opened the five pictures after the timed pass. From left to right, the person beside the part gives it scale. The close-up shows a waist and little openings around the foot. The third shows bright copper above a silver bell against blue. The fourth looks into a copper opening surrounded by pipes. The fifth shows the whole engine against white. The fourth is the closest visual match to the glowing circle on black. The drawing makes the repeated grooves far easier to see. I couldn’t place the ring along the height of the engine from that view.

## One change

**Open with one branch lit and invite me to tap it.** Keep “Grow them back” for the full sweep. In a separate check after the timer, one branch still linked all 384 grooves. Cutting it dimmed the entire blue ring and dropped the linked count to zero. Tapping one tip brought all 384 back. That pair of taps would put the most revealing moment within reach on a short ride. The proposed opening is untested.

## Test record

- Source for the 20 seconds and portrait setting was the request. I guessed a 390 × 844 CSS pixel phone viewport at scale 1. I used local `ring.html` in Chromium 156.0.8078.47 with touch enabled. I started the timer at navigation and used only what appeared on screen to choose gestures.
- The start, five swipe screenshots and timed end frame supplied the counts. Branches went 32 → 27 → 21 → 14 → 9 → 4. The linked count stayed at 384. The last swipe frame and the timer frame matched byte for byte.
- For the picture comparison I decoded the supplied `compare.jpg.b64` with `base64 -d`. The visual matches and attention judgments are my impressions.
- The weakest part of the test is touch accuracy. I sent screen coordinates, so I can’t judge a moving rider’s grip. Even here I tapped a dark neighbor at one branch left and restored it by mistake. I reset, repeated the sweeps and tapped the lit tips to check zero and recovery. These checks were outside the timed pass.
