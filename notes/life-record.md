# Record for work/life.md

The page separates fatigue, creep rate and rupture life so a visitor can see why a cooler peak alone cannot establish a longer life. The decisive observation was a change of shape over successive cycles in [NASA TP-1834, pp. 7–8, 16–17](https://ntrs.nasa.gov/api/citations/19810011648/downloads/19810011648.pdf#page=20). There is no GRCop-42 calibration in those tests.

## Inputs and scope

- [Engine Teams, Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) supplies the parent credit. The section dimensions come from the supplied `geometry.json`, keyed by z = 0 in mm. The fields r, count, depth, width, wall, peak and limit belong to the supplied model. The material names come from `inputs/commission.md`, metals row. Neither the 968 K peak nor the 1,000 K limit was independently established. The Celsius conversion subtracts 273.15.
- The floor arc convention is an interpretation of the supplied width, consistent with the sector model. Circumference divided by count gives pitch. Pitch less width gives rib arc. The layout marks intermediate depths, axial profile, chamber length and count transitions as guessed. No guessed values for the section cycle, wall loss or life were used.
- [Demeneghi et al.](https://www.researchgate.net/publication/388010818_Effect_of_Surface_Finish_and_Temperature_on_Low_Cycle_Fatigue_Behavior_of_GRCop-42) provide method in §2, means, standard deviations and counts in Table 5, and first and midlife stresses in Table 6. The selection covers the three highest tabulated temperatures. Arithmetic uses half the total range for amplitude, the ratio of extreme-range mean lives, and 100 times one minus midlife stress divided by first-cycle stress. These use published rounded means.
- [NASA 20220008606, Table 6](https://ntrs.nasa.gov/api/citations/20220008606/downloads/GRCop42%20MP%20BO%20ACO%20Draft_final.pdf#page=29) gives the LM-4 specimens, frequencies and stopping rule. Fahrenheit conversion uses (F − 32) × 5/9. Matching only temperature and range keeps the 1.35% row separate.
- [NASA 20120001785](https://ntrs.nasa.gov/api/citations/20120001785/downloads/20120001785.pdf#page=12) gives the paired constant-load measurements and detector rule on pp. 11–13. Eq. (2), Table VI run 40 and Tables XIX–XX give the inputs, coefficients and log errors. The code uses only terms active for that published as-extruded sample. Figs. 22–23 show the measurement scatter. A factor of ten raised to a log error describes the fitted scatter, with no assumed probability coverage.
- The exclusions are documented in [Gradl et al., Figs. 3, 4, 10 and 11](https://ntrs.nasa.gov/api/citations/20190030433/downloads/20190030433.pdf#page=9) for wrought material, [Smith et al., slides 16–18](https://ntrs.nasa.gov/api/citations/20230013265/downloads/GRCop_MSandT_Presentation.pdf#page=18) for chemistry outside specification and [Bassi, public file status](https://www.politesi.polimi.it/handle/10589/261180) for unavailable text.
- Matched wall histories, validated damage interaction and a redrawn section life test are not on file. The evidence cannot establish which section fails first.

## Verification by the analysis agent

Python 3.12.14 ran the code retrieved from the saved page with the supplied geometry. The output matched the output block exactly. The nine mean and standard deviation pairs matched the Markdown table. An independent text extraction from the NASA PDF matched the cycle counts and ranges for all three LM-4 rows. These checks assess transcription and reproducibility. No wall mechanics experiment or independent validation of a life model was performed.

SHA-256 of the supplied layout, saved report, extracted Python and output in that order

```text
11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b  geometry.json
0d1c8541ebbdd522b90b7f87a89bc168ed58642d17b07a67249488ea82b097d2  life.md
4ab6895d3f330d890bb19fc4b8cf50616deef7a07b7086cb74c485d364787544  life.py
cf0c004ce67124c7ff871fb35cd7659e5fca2eac30439c11cb814d88887f405f  run.txt
```
