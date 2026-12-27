# Where the numbers came from

I dropped the first 16,817 cell test. Even though checkMesh printed “Mesh OK.” the wall had a shared edge and out19 had four faces where every other mouth had two. The patch selector had counted a step in the nearby pipe. The replacement separates the upstream groove and pipe with at least one row of solid cells and checks that all 24 patches have exactly 2m² faces at width resolution m. The audit rejects a mesh with conflicting points. This is a numerical clearance assumption.

## Inputs and choices

* Supplied geometry.json in mm gives lip 450, ring bore 17.2, slot 10, width 1.3, wall 0.7, depths and radii along z, parent diameter 16.7, daughter diameter 13.2, last fork 386 and 384 mouths. The ring radius 210 comes from network.js and shape.js, including their guessed 10 mm offset. The 22.5° span and 24 outlets are requested. The given profile includes guessed intermediate sections.
* shape.js edges 16, 32 and 33 give the last parent and daughter paths. I use the final four parent segments starting at z 377 and both daughter paths. I rotate their common plane of symmetry to zero. Arc indices increase with angle. Local mouth 0 is site 378, mouth 6 is site 0 and mouth 18 is site 12. Cuts are midway along arcs 377 and 17. These cuts and the choice of daughter to close are guessed.
* The mesh samples circular sections on constant z planes, a circular ring in radius and z, and a continuous 10 mm axial band centred on the lip extending inward to the wall. The slot orientation and extent are guessed. Six mm groove stubs follow the supplied profile upstream from the slot. Their angular width matches the given linear width at mid depth at the outlet. The closed leg ends at z 438. These lengths, flat end, steps, spacings, sampled surfaces and clearances are guessed. No smooth blend or measured port geometry on file. The slot also crosses both open cuts.
* evaluate.js and table.json supply the anchored jacket curve at skin index 0. network.js supplies the resistance law, Darcy factor 0.015, fork coefficient 0.6, mixing coefficient 1, slot coefficient 1 and density 427.3039524949241 kg/m³. The coefficients are guesses. The Node script checks the geometry hash in the table and reruns network with the cached curve at sub = 12. For each node the pressure is supply minus solved network loss plus interpolated jacket drop plus slot drop. This leaves spare pressure downstream as in network.md. Half the signed arc drop is subtracted to get the cut pressure. The direct pressure sum and individual edge sum are independent arithmetic checks on the same network.
* As in network.md I used CoolProp 8.1.0 methane at the supplied inlet state. The kinematic viscosity is PropsSI('V','T',136,'P',433e5,'Methane') divided by PropsSI('D','T',136,'P',433e5,'Methane'), or 2.7112939274941096e-7 m²/s. Both properties are frozen. Heat, density changes, skin roughness, conjugate wall and damage physics are absent.
* jet.md supplies the OpenFOAM 1912 steady SST scheme, smooth wall functions and pressure profile alternatives. The deck uses guessed inlet k = 0.06 m²/s² and omega = 450 per second, guessed relaxation, solver tolerances and iteration budgets. The feed velocity is uniform and normal to the z cut. The mouth condition scales the outlet velocity to the network flow. Both use zero pressure gradient. The static cut test uses pressureInletUniformVelocity. The total cut test adds one bulk velocity head from the network arc mass and round ring area to the network static pressure and uses pressureInletOutletVelocity. The static export test uses the latter velocity condition without the head adjustment. The network itself has no unique resolved pressure profile. These are separate assumptions.
* The pressure sample is the volume weighted mean over cells with centres inside the nominal circular bore and one pitch around the live tip. Weights use midpoint radius times angular, radial and axial widths. The feed plane average uses mass flux. Moving the ring sample one pitch each way tests placement sensitivity. This is a guessed correspondence between one node and the jet region.
* Debian OpenFOAM 1912.200626-3+b1 was extracted into the workspace along with dependencies. Node 22.24.0 and NumPy 2.5.5. All logged runs are serial CPU. Run labels match the commands in sectorflow.md. Times are the solver's cumulative ExecutionTime in seconds. The testing agent is the author. Independent tester and experimental measurement are not on file.



## Further checks

* I summed saved internal phi across the axial cell layer nearest z 434 mm by splitting faces on the two sides of the fork. This is upstream of the cap, ring and short grooves. The values are signed kg/s. The 24 mouth totals come from phi. Where p is zeroGradient I use the owner cell's written value. The audit retains reverse face counts in each case.
* The OpenFOAM yPlus function failed here with an IOstream error. For the two smaller grids I instead report a proxy. For every wall face use the normal distance from the approximate owner centre to the face plane, multiply by 0.09 to the quarter power and the square root of owner k, then divide by cold kinematic viscosity. The 0.09 factor is the guessed coefficient used in jet.md. The proxy is unweighted across faces. No wall accuracy bound follows.
* Runs I and J use mask 10. Only tips 1 and 3 are open on the entire ring. Tip 3 is outside this cut. The model supplies 4.565 kg/s per tip, sixteen times 9.13/32. Arc 377 and 17 midpoint pressures are 398.86300359 and 399.06079420 bar. I holds these as static pressure. J uses totalPressure with those same numbers, static on outward faces and with a velocity head subtracted on inward faces. No added inlet head for these two export cuts. E tests the single surviving tip mask 2 at static cut pressures. Its predicted feed drop is the sum of stubBar and twigBar[1] from that separate Node run. E also drifts. For these large exports the whole cut sum divided by the much smaller mouth flow is a poor comparison. Use the parent to ring drop instead.
* Startup H and G use the same mask as B. Peak child RSS in KiB and elapsed seconds are printed by deck.py. The solver times include startup and field writes and exclude checkMesh. H used 904,909 cells with a factor of 1.05 on axial subdivisions only. G used 3,074,495. A preliminary 854,358 cell capacity run at width 4 and default axial spacing also passed checkMesh and completed four steps, below the 900,000 target. At width 9 the occupancy mask counts 10,014,823. This count alone demonstrates neither meshing nor solving at that size.

I extracted the three scripts from the Markdown and ran B again in a fresh case K. The p and phi files at step 1,200 each matched byte for byte. The SHA-256 checks are below.

```
41393d9149b1f6f2108a27cbc4e3414a90f9d7b2383562d7b38af45cb52c1403  runB/1200/p
3a10ca02292aac80930f14489d266c1b5599a9b0a68efeea0ba1369628b73c44  runB/1200/phi
41393d9149b1f6f2108a27cbc4e3414a90f9d7b2383562d7b38af45cb52c1403  runK/1200/p
3a10ca02292aac80930f14489d266c1b5599a9b0a68efeea0ba1369628b73c44  runK/1200/phi
```

## Input digests and network transfer for mask -2

```json
{
  "mask": -2,
  "hashes": {
    "geometry.json": "11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b",
    "table.json": "31c16c172a2db4dc97d92e25e07099ef7bd2fbe37891b55fc16f182e30aa3bbf",
    "network.js": "da652dface799341579fde3ab7fbbff4462d7b4004f19dba88c4685be3dfd11b",
    "evaluate.js": "9ecd62287a4bcd5c8769fff732cf50089d1c7e47fcb793231c1949a44ecfa380",
    "shape.js": "916ff5090918150b5475dbc6098de8cbcf35b8fbc2356e55041cbd57befce717"
  },
  "rho": 427.3039524949241,
  "n": 384,
  "pitch": 3.4361169648638366,
  "R": 210,
  "network": {
    "mass": 9.129999999999999,
    "loss": 86.00851236111505,
    "residual": 3.891252660241513e-16,
    "pResidual": 5.258016244624741e-13,
    "err": 5.038326391293077e-13,
    "iterations": 4
  },
  "cuts": [
    {
      "arc": 377,
      "pBar": 432.3524488269121,
      "kgIn": 0.07291471112475495
    },
    {
      "arc": 17,
      "pBar": 432.35290929051405,
      "kgIn": 0.11668708211069148
    }
  ],
  "tip": [
    0,
    0.3810205254770602
  ],
  "parent": 0.3810205254770602,
  "parentBar": 432.5054050884796,
  "stubBar": 0.00030381727363120136,
  "twigBar": [
    0,
    0.15220674906771814
  ],
  "mouths": [
    {
      "id": 378,
      "kgOut": 0.023775886031377508,
      "pBar": 432.34684474523397
    },
    {
      "id": 379,
      "kgOut": 0.02377588563622676,
      "pBar": 432.34684317715386
    },
    {
      "id": 380,
      "kgOut": 0.023775885530954857,
      "pBar": 432.3468427594024
    },
    {
      "id": 381,
      "kgOut": 0.023775885530542662,
      "pBar": 432.3468427577667
    },
    {
      "id": 382,
      "kgOut": 0.023775885611114305,
      "pBar": 432.3468430774999
    },
    {
      "id": 383,
      "kgOut": 0.02377588595686453,
      "pBar": 432.3468444495435
    },
    {
      "id": 0,
      "kgOut": 0.023775886752812475,
      "pBar": 432.3468476081106
    },
    {
      "id": 1,
      "kgOut": 0.023775888183977356,
      "pBar": 432.3468532874146
    },
    {
      "id": 2,
      "kgOut": 0.02377589043537834,
      "pBar": 432.34686222166874
    },
    {
      "id": 3,
      "kgOut": 0.023775893692034755,
      "pBar": 432.346875145087
    },
    {
      "id": 4,
      "kgOut": 0.0237758981389658,
      "pBar": 432.3468927918829
    },
    {
      "id": 5,
      "kgOut": 0.023775903961191003,
      "pBar": 432.3469158962715
    },
    {
      "id": 6,
      "kgOut": 0.023775911343729972,
      "pBar": 432.3469451924684
    },
    {
      "id": 7,
      "kgOut": 0.023775920471602374,
      "pBar": 432.34698141468965
    },
    {
      "id": 8,
      "kgOut": 0.02377593152982832,
      "pBar": 432.3470252971535
    },
    {
      "id": 9,
      "kgOut": 0.023775944703427976,
      "pBar": 432.34707757407875
    },
    {
      "id": 10,
      "kgOut": 0.023775960177422062,
      "pBar": 432.347138979687
    },
    {
      "id": 11,
      "kgOut": 0.02377597813683152,
      "pBar": 432.34721024820135
    },
    {
      "id": 12,
      "kgOut": 0.023775998766677908,
      "pBar": 432.34729211384797
    },
    {
      "id": 13,
      "kgOut": 0.023775998765890944,
      "pBar": 432.3472921107251
    },
    {
      "id": 14,
      "kgOut": 0.023775998842123402,
      "pBar": 432.3472924132392
    },
    {
      "id": 15,
      "kgOut": 0.023775999178822158,
      "pBar": 432.34729374936467
    },
    {
      "id": 16,
      "kgOut": 0.02377599996100796,
      "pBar": 432.3472968533214
    },
    {
      "id": 17,
      "kgOut": 0.0237760013737017,
      "pBar": 432.3473024593299
    }
  ],
  "out": 0.5706223187125067,
  "work": {
    "parent": 0.00011576061724796814,
    "twigs": 0.05799389551093701,
    "ring": 0.00012508101135207087,
    "slot": 0.0031968407022575952
  },
  "lossBar": 0.10765715925798788,
  "byP": 0.10765715925790072
}
```

## Saved field checks

```json
{
  "runA": {
    "ended": true,
    "history": [
      {
        "step": 300,
        "cells": 16785,
        "CPU": 16.56,
        "residuals": {
          "Ux": 0.000671321238661,
          "Uy": 0.00064222852444,
          "Uz": 0.000688834453567,
          "p": 0.00467457355518,
          "omega": 0.000623760319569,
          "k": 0.00202623859686
        },
        "maxRes": 0.00467457355518,
        "out": 0.570622318712562,
        "balance": 0.00024404447664908515,
        "cutIn": [
          0.3251613650360121,
          -0.13542031457528111
        ],
        "staticBar": 1.1385030346306029,
        "lossBar": 0.6307136910939306,
        "deltaPercent": 485.8539231770908,
        "feedToLeftStatic": 0.23526286676732566,
        "maxMouthErr": 1.3273826482418372e-12,
        "feedStaticBar": 0.24037850548120443,
        "feedTotalToStaticBar": 0.27478570921287004,
        "feedAdjacentBar": [
          0.26770152230678235,
          0.23622128809828
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 57.614328795546484,
        "branchKg": [
          0.0000028296247224648962,
          0.3809935753913212
        ],
        "yProxy_min_median_max": [
          19.995498389070512,
          525.7699211812348,
          6535.51178811239
        ]
      },
      {
        "step": 600,
        "cells": 16785,
        "CPU": 31.53,
        "residuals": {
          "Ux": 0.000523783777979,
          "Uy": 0.000541746286107,
          "Uz": 0.000325628093199,
          "p": 0.00453529847748,
          "omega": 0.000563073020132,
          "k": 0.00125154417301
        },
        "maxRes": 0.00453529847748,
        "out": 0.5706223187125621,
        "balance": 0.00018660496837788316,
        "cutIn": [
          0.5412364561148882,
          -0.3515281819195527
        ],
        "staticBar": 1.1240538845490906,
        "lossBar": 0.6350351019943223,
        "deltaPercent": 489.8679719688074,
        "feedToLeftStatic": 0.2788162427165568,
        "maxMouthErr": 1.481703648664734e-12,
        "feedStaticBar": 0.26562359710728345,
        "feedTotalToStaticBar": 0.3000308008389491,
        "feedAdjacentBar": [
          0.26073675281334513,
          0.2779482448306962
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 74.16734032235142,
        "branchKg": [
          0.0000021798417895047064,
          0.38099968841877063
        ],
        "yProxy_min_median_max": [
          19.960462332079583,
          448.8757269165312,
          7008.642104297556
        ],
        "drift": 0.006851620571128869
      },
      {
        "step": 900,
        "cells": 16785,
        "CPU": 46.46,
        "residuals": {
          "Ux": 0.025698372858,
          "Uy": 0.0115387168848,
          "Uz": 0.0137688080067,
          "p": 0.0333007158759,
          "omega": 0.009178633516,
          "k": 0.0291815691201
        },
        "maxRes": 0.0333007158759,
        "out": 0.5706223187125192,
        "balance": 0.00021446225424503733,
        "cutIn": [
          0.7418601614179201,
          -0.5521359912335728
        ],
        "staticBar": 1.1579164501518429,
        "lossBar": 0.680278617503682,
        "deltaPercent": 531.8935240279499,
        "feedToLeftStatic": 0.2997683304051661,
        "maxMouthErr": 1.0609291223317996e-12,
        "feedStaticBar": 0.2744844447345363,
        "feedTotalToStaticBar": 0.308891648466202,
        "feedAdjacentBar": [
          0.2512960824440006,
          0.3125407584512883
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 79.97732964953055,
        "branchKg": [
          0.00003883625513900216,
          0.38083419494386567
        ],
        "yProxy_min_median_max": [
          19.979010240069453,
          464.9498149760831,
          8487.238500778725
        ],
        "drift": 0.07124569235192313
      },
      {
        "step": 1200,
        "cells": 16785,
        "CPU": 62.22,
        "residuals": {
          "Ux": 0.00707858834765,
          "Uy": 0.00201512566865,
          "Uz": 0.00207395461501,
          "p": 0.0189061731669,
          "omega": 0.00348872809026,
          "k": 0.00901129260803
        },
        "maxRes": 0.0189061731669,
        "out": 0.5706223187125193,
        "balance": 0.0014812193409683907,
        "cutIn": [
          0.7589513804745509,
          -0.568504370424132
        ],
        "staticBar": 1.1620326784502217,
        "lossBar": 0.6824779924276191,
        "deltaPercent": 533.936467515495,
        "feedToLeftStatic": 0.3260841467872617,
        "maxMouthErr": 1.0198508704206688e-12,
        "feedStaticBar": 0.27552162197687946,
        "feedTotalToStaticBar": 0.3099288257085451,
        "feedAdjacentBar": [
          0.25283519267078647,
          0.31305225155378175
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 80.65739875374052,
        "branchKg": [
          0.000012805534260476424,
          0.3808858353881469
        ],
        "yProxy_min_median_max": [
          19.990085220795088,
          464.94809378669385,
          7467.644804213294
        ],
        "drift": 0.0032330502052346777
      }
    ]
  },
  "runB": {
    "ended": true,
    "history": [
      {
        "step": 300,
        "cells": 16785,
        "CPU": 17.56,
        "residuals": {
          "Ux": 0.00019361826784,
          "Uy": 0.000131759575087,
          "Uz": 0.0000432825373752,
          "p": 0.00117005765469,
          "omega": 0.000108628631905,
          "k": 0.000399235278865
        },
        "maxRes": 0.00117005765469,
        "out": 0.570622318712562,
        "balance": 0.00000909428131177394,
        "cutIn": [
          0.1271459840094529,
          0.06246099862603278
        ],
        "staticBar": 1.1263850010419236,
        "lossBar": 0.6206236122534042,
        "deltaPercent": 476.48150529975607,
        "feedToLeftStatic": 0.26275111069255513,
        "maxMouthErr": 1.5494272531668685e-12,
        "feedStaticBar": 0.22815794506525577,
        "feedTotalToStaticBar": 0.2625651487969214,
        "feedAdjacentBar": [
          0.26210855657425003,
          0.2222701324239345
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 49.601401751136606,
        "branchKg": [
          -6.557334216990007e-7,
          0.3810244267592188
        ],
        "yProxy_min_median_max": [
          19.915996282411268,
          582.008345066303,
          2183.9112393509754
        ]
      },
      {
        "step": 600,
        "cells": 16785,
        "CPU": 32.95,
        "residuals": {
          "Ux": 0.0000118151004254,
          "Uy": 0.00000746231835588,
          "Uz": 0.00000296680063065,
          "p": 0.0000987871599562,
          "omega": 0.0000117932808289,
          "k": 0.0000280099012582
        },
        "maxRes": 0.0000987871599562,
        "out": 0.5706223187123911,
        "balance": 0.0000035537975105538696,
        "cutIn": [
          0.12758978969539916,
          0.062009975663850664
        ],
        "staticBar": 1.1254184238225926,
        "lossBar": 0.6198392119603641,
        "deltaPercent": 475.7528957967313,
        "feedToLeftStatic": 0.262441496762239,
        "maxMouthErr": 1.4822587601770465e-12,
        "feedStaticBar": 0.22792598117682655,
        "feedTotalToStaticBar": 0.26233318490849217,
        "feedAdjacentBar": [
          0.2616375448805183,
          0.22212670553516436
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 49.44930482172778,
        "branchKg": [
          3.1270615478435624e-8,
          0.3810202776890396
        ],
        "yProxy_min_median_max": [
          19.924173187393006,
          581.5372425452942,
          2205.8143112087955
        ],
        "drift": -0.0012638905087611896
      },
      {
        "step": 900,
        "cells": 16785,
        "CPU": 49.3,
        "residuals": {
          "Ux": 0.0000045079771416,
          "Uy": 0.00000209988384018,
          "Uz": 0.00000118235150394,
          "p": 0.0000574045371916,
          "omega": 0.00000643049498158,
          "k": 0.00000841687866402
        },
        "maxRes": 0.0000574045371916,
        "out": 0.5706223187124339,
        "balance": 0.000002765907173546854,
        "cutIn": [
          0.12759544657412314,
          0.06200476837298042
        ],
        "staticBar": 1.1254767445426375,
        "lossBar": 0.6198891629339935,
        "deltaPercent": 475.7992939870364,
        "feedToLeftStatic": 0.26245815813132023,
        "maxMouthErr": 1.4379608614945028e-12,
        "feedStaticBar": 0.2279409143095797,
        "feedTotalToStaticBar": 0.26234811804124536,
        "feedAdjacentBar": [
          0.26166686844037024,
          0.22213619970701556
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 49.45909636149539,
        "branchKg": [
          -1.9201782539152987e-9,
          0.3810205157332945
        ],
        "yProxy_min_median_max": [
          19.923696332118727,
          581.5821868061073,
          2205.03871567934
        ],
        "drift": 0.00008058698556911992
      },
      {
        "step": 1200,
        "cells": 16785,
        "CPU": 67.41,
        "residuals": {
          "Ux": 0.00000558701256621,
          "Uy": 0.00000405997342066,
          "Uz": 0.00000169674996287,
          "p": 0.0000735013154137,
          "omega": 0.0000109027105464,
          "k": 0.0000131435699079
        },
        "maxRes": 0.0000735013154137,
        "out": 0.5706223187125621,
        "balance": 0.0000042482257780825395,
        "cutIn": [
          0.12759657137344504,
          0.062007645994595274
        ],
        "staticBar": 1.1254758791211987,
        "lossBar": 0.6198894840796402,
        "deltaPercent": 475.79959229106817,
        "feedToLeftStatic": 0.26245563543048855,
        "maxMouthErr": 1.481703648664734e-12,
        "feedStaticBar": 0.22794066568390775,
        "feedTotalToStaticBar": 0.2623478694155734,
        "feedAdjacentBar": [
          0.2616665572793666,
          0.222135613711217
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 49.45893333956328,
        "branchKg": [
          6.857284826554617e-9,
          0.38102055672640867
        ],
        "yProxy_min_median_max": [
          19.923844963649938,
          581.5821749180315,
          2205.1003359279707
        ],
        "drift": 5.180694644391082e-7
      }
    ]
  },
  "runC": {
    "ended": true,
    "history": [
      {
        "step": 300,
        "cells": 128077,
        "CPU": 129.05,
        "residuals": {
          "Ux": 0.00175386326832,
          "Uy": 0.00108426331924,
          "Uz": 0.000613993212728,
          "p": 0.00887248864167,
          "omega": 0.000825299486785,
          "k": 0.00262014170273
        },
        "maxRes": 0.00887248864167,
        "out": 0.5706223187125279,
        "balance": 0.000012238137979154307,
        "cutIn": [
          0.09921080086892115,
          0.09038400901209455
        ],
        "staticBar": 1.060634532199008,
        "lossBar": 0.5525875241413784,
        "deltaPercent": 413.28451163862366,
        "feedToLeftStatic": 0.20504530969043305,
        "maxMouthErr": 2.369215934550084e-13,
        "feedStaticBar": 0.16242984344041134,
        "feedTotalToStaticBar": 0.19841420644382798,
        "feedAdjacentBar": [
          0.1938680730275967,
          0.15935760807218982
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 6.503993354047766,
        "branchKg": [
          -0.000005467599671475185,
          0.3810350210084677
        ],
        "yProxy_min_median_max": [
          5.690688092918635,
          294.445972359962,
          1471.2096702577512
        ]
      },
      {
        "step": 600,
        "cells": 128077,
        "CPU": 259.21,
        "residuals": {
          "Ux": 0.00125163579141,
          "Uy": 0.000675113475014,
          "Uz": 0.000427433639319,
          "p": 0.00727504919214,
          "omega": 0.000572075453864,
          "k": 0.00123497385633
        },
        "maxRes": 0.00727504919214,
        "out": 0.5706223187124766,
        "balance": 0.000006359358949494891,
        "cutIn": [
          0.08087072172221713,
          0.10873470030556705
        ],
        "staticBar": 1.0496530475438126,
        "lossBar": 0.543200222550452,
        "deltaPercent": 404.5648856930506,
        "feedToLeftStatic": 0.2046233598237884,
        "maxMouthErr": 3.0730973321624333e-13,
        "feedStaticBar": 0.16229669352697346,
        "feedTotalToStaticBar": 0.19828105653039013,
        "feedAdjacentBar": [
          0.18731932165571474,
          0.15882510132795657
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 6.4166879845694025,
        "branchKg": [
          0.0000028119183378446677,
          0.3810097499358995
        ],
        "yProxy_min_median_max": [
          6.476447975749949,
          296.1518017938426,
          1462.7458027364517
        ],
        "drift": -0.01698789998111616
      },
      {
        "step": 900,
        "cells": 128077,
        "CPU": 373.01,
        "residuals": {
          "Ux": 0.000570629761767,
          "Uy": 0.000224511341399,
          "Uz": 0.000243187956051,
          "p": 0.00466797385061,
          "omega": 0.00036304185019,
          "k": 0.000500456207818
        },
        "maxRes": 0.00466797385061,
        "out": 0.5706223187125192,
        "balance": 0.0000016767260931690261,
        "cutIn": [
          0.07431946756224682,
          0.11528328245076197
        ],
        "staticBar": 1.0485105582212515,
        "lossBar": 0.541773217971828,
        "deltaPercent": 403.23937739573023,
        "feedToLeftStatic": 0.20589908018469652,
        "maxMouthErr": 4.2876813211023546e-13,
        "feedStaticBar": 0.1644665057711282,
        "feedTotalToStaticBar": 0.20045086877454482,
        "feedAdjacentBar": [
          0.1888280152723279,
          0.1603779690793938
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 7.8394171083327135,
        "branchKg": [
          0.0000028979580947461304,
          0.3810173648556729
        ],
        "yProxy_min_median_max": [
          6.840210530315221,
          295.78216561003643,
          1475.2721457938283
        ],
        "drift": -0.002627032389500683
      },
      {
        "step": 1200,
        "cells": 128077,
        "CPU": 498.34,
        "residuals": {
          "Ux": 0.000448865189229,
          "Uy": 0.000147154731131,
          "Uz": 0.000222623650982,
          "p": 0.00390944053806,
          "omega": 0.000318469956299,
          "k": 0.000361717632133
        },
        "maxRes": 0.00390944053806,
        "out": 0.5706223187125279,
        "balance": 0.000006631857042565213,
        "cutIn": [
          0.07460911080190727,
          0.11498889814813593
        ],
        "staticBar": 1.0475722862507646,
        "lossBar": 0.5412757112498973,
        "deltaPercent": 402.77725604183263,
        "feedToLeftStatic": 0.20436424622596777,
        "maxMouthErr": 2.8399504969911504e-13,
        "feedStaticBar": 0.16344269878640183,
        "feedTotalToStaticBar": 0.19942706178981845,
        "feedAdjacentBar": [
          0.18788304984418835,
          0.15942820297012505
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 7.168114778738777,
        "branchKg": [
          -7.213858685158251e-7,
          0.3810264301896419
        ],
        "yProxy_min_median_max": [
          6.07454879098291,
          297.0893010652367,
          1476.838803310656
        ],
        "drift": -0.0009182933106091085
      }
    ]
  },
  "runD": {
    "ended": true,
    "history": [
      {
        "step": 500,
        "cells": 16785,
        "CPU": 34.13,
        "residuals": {
          "Ux": 0.000131304028605,
          "Uy": 0.0000867924044659,
          "Uz": 0.0000282108216687,
          "p": 0.00115794903566,
          "omega": 0.00006970768459,
          "k": 0.00027820381725
        },
        "maxRes": 0.00115794903566,
        "out": 0.5706223187126048,
        "balance": 3.6504828422428446e-8,
        "cutIn": [
          0.12560838392648835,
          0.06399338847868107
        ],
        "staticBar": 1.1388674313519909,
        "lossBar": 0.6327871191948301,
        "deltaPercent": 487.77987786063466,
        "feedToLeftStatic": 0.272084540059596,
        "maxMouthErr": 1.4230838729645257e-12,
        "feedStaticBar": 0.23692002527608355,
        "feedTotalToStaticBar": 0.2713272290077492,
        "feedAdjacentBar": [
          0.27052678279936343,
          0.23154675503764643
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 55.346630046477465,
        "branchKg": [
          -2.2322704935827145e-9,
          0.381020539203746
        ],
        "yProxy_min_median_max": [
          17.232029875731566,
          585.5709342992308,
          2209.715395598687
        ]
      },
      {
        "step": 1000,
        "cells": 16785,
        "CPU": 69.64,
        "residuals": {
          "Ux": 0.00000848661301745,
          "Uy": 0.000004943546711,
          "Uz": 0.0000019780656644,
          "p": 0.000111886207242,
          "omega": 0.0000115411866915,
          "k": 0.000020693491919
        },
        "maxRes": 0.000111886207242,
        "out": 0.5706223187124766,
        "balance": 2.278387529772453e-9,
        "cutIn": [
          0.1258993738379028,
          0.06370242069770678
        ],
        "staticBar": 1.137794852806894,
        "lossBar": 0.6319024909313176,
        "deltaPercent": 486.95816914232023,
        "feedToLeftStatic": 0.27171720078371686,
        "maxMouthErr": 1.0357270596728085e-12,
        "feedStaticBar": 0.23665860797247412,
        "feedTotalToStaticBar": 0.27106581170413974,
        "feedAdjacentBar": [
          0.2700151894399547,
          0.23138099258537073
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 55.17522074030234,
        "branchKg": [
          4.754774909368347e-10,
          0.3810205227830235
        ],
        "yProxy_min_median_max": [
          17.23213408432909,
          585.1297475685549,
          2227.070510070242
        ],
        "drift": -0.0013979871534650634
      },
      {
        "step": 1500,
        "cells": 16785,
        "CPU": 105.93,
        "residuals": {
          "Ux": 0.00000229886225361,
          "Uy": 9.83083161405e-7,
          "Uz": 7.45578436812e-7,
          "p": 0.0000362692915948,
          "omega": 0.0000117368971115,
          "k": 0.00000729562790465
        },
        "maxRes": 0.0000362692915948,
        "out": 0.5706223187125193,
        "balance": 2.9627528293674868e-9,
        "cutIn": [
          0.1259180747004162,
          0.06368371684452472
        ],
        "staticBar": 1.137877854467465,
        "lossBar": 0.6319731100033018,
        "deltaPercent": 487.02376540407465,
        "feedToLeftStatic": 0.27174681271546325,
        "maxMouthErr": 1.4822587601770465e-12,
        "feedStaticBar": 0.2366775450839357,
        "feedTotalToStaticBar": 0.2710847488156014,
        "feedAdjacentBar": [
          0.27005300285199807,
          0.2313928004968291
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 55.187637657972964,
        "branchKg": [
          -2.0014888928826702e-10,
          0.3810205267313847
        ],
        "yProxy_min_median_max": [
          17.232123128416628,
          585.1396544917504,
          2226.589682476164
        ],
        "drift": 0.00011175628043513797
      },
      {
        "step": 2000,
        "cells": 16785,
        "CPU": 140.41,
        "residuals": {
          "Ux": 0.00000188165977979,
          "Uy": 7.02999194043e-7,
          "Uz": 6.40940989752e-7,
          "p": 0.0000433695599442,
          "omega": 0.0000107039144518,
          "k": 0.00000928368017347
        },
        "maxRes": 0.0000433695599442,
        "out": 0.5706223187124765,
        "balance": 1.1661452352034125e-8,
        "cutIn": [
          0.1259162438291271,
          0.06368555606066877
        ],
        "staticBar": 1.13787066549787,
        "lossBar": 0.6319669987497705,
        "deltaPercent": 487.0180888159374,
        "feedToLeftStatic": 0.27174708866088754,
        "maxMouthErr": 1.6366907829024058e-12,
        "feedStaticBar": 0.23667658162095903,
        "feedTotalToStaticBar": 0.27108378535262473,
        "feedAdjacentBar": [
          0.27005067440140684,
          0.2313924936378029
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 55.18700592274322,
        "branchKg": [
          1.5348954543885969e-10,
          0.38102052361077965
        ],
        "yProxy_min_median_max": [
          17.23212125040011,
          585.1396543888225,
          2226.6367959585464
        ],
        "drift": -0.00000967011639352311
      }
    ]
  },
  "runI": {
    "ended": true,
    "history": [
      {
        "step": 400,
        "cells": 16785,
        "CPU": 25.85,
        "residuals": {
          "Ux": 0.000298048724419,
          "Uy": 0.000176515066312,
          "Uz": 0.0000496568117344,
          "p": 0.00177474036858,
          "omega": 0.000150840643476,
          "k": 0.000456074584939
        },
        "maxRes": 0.00177474036858,
        "out": 0.5731744578346648,
        "balance": 3.331630557055822e-7,
        "cutIn": [
          -1.94736682424813,
          -2.0444589088768375
        ],
        "staticBar": 306.51684799910043,
        "lossBar": 305.9641071965603,
        "deltaPercent": 74.07418521711064,
        "feedToLeftStatic": 38.26819024090304,
        "maxMouthErr": 1.341149413747189e-12,
        "feedStaticBar": 32.43799225797385,
        "feedTotalToStaticBar": 37.37693736692328,
        "feedAdjacentBar": [
          34.92012062528458,
          32.250044780668524
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 48.17304693869646,
        "branchKg": [
          1.3159529140373788e-8,
          4.564999737683464
        ],
        "yProxy_min_median_max": [
          230.8629229117994,
          4905.506877547032,
          12457.175779836505
        ]
      },
      {
        "step": 800,
        "cells": 16785,
        "CPU": 49.78,
        "residuals": {
          "Ux": 0.000693430659752,
          "Uy": 0.000601468728247,
          "Uz": 0.00014387781194,
          "p": 0.00214924877618,
          "omega": 0.000457258735273,
          "k": 0.00138228940658
        },
        "maxRes": 0.00214924877618,
        "out": 0.5731744578346007,
        "balance": 6.101152863846389e-7,
        "cutIn": [
          -0.7270668152100221,
          -3.2647583772519573
        ],
        "staticBar": 340.66150411905915,
        "lossBar": 441.7291272558811,
        "deltaPercent": 151.3158769447887,
        "feedToLeftStatic": 42.39705872640615,
        "maxMouthErr": 1.6844303729612875e-12,
        "feedStaticBar": 34.55342433455977,
        "feedTotalToStaticBar": 39.49236944350921,
        "feedAdjacentBar": [
          37.051655613830945,
          34.55192348835804
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 57.83609925977646,
        "branchKg": [
          -7.253825262927e-8,
          4.564999583256755
        ],
        "yProxy_min_median_max": [
          230.90693881355196,
          5498.11904375934,
          20008.238441255893
        ],
        "drift": 0.4437285840593759
      },
      {
        "step": 1200,
        "cells": 16785,
        "CPU": 73.6,
        "residuals": {
          "Ux": 0.000379075087986,
          "Uy": 0.000390822761561,
          "Uz": 0.000113390904244,
          "p": 0.00235035904705,
          "omega": 0.000275679089208,
          "k": 0.00102454213357
        },
        "maxRes": 0.00235035904705,
        "out": 0.5731744578345579,
        "balance": 3.5515538110190027e-7,
        "cutIn": [
          0.8286224152557866,
          -4.820447753854314
        ],
        "staticBar": 418.57598929877713,
        "lossBar": 1011.9606849160415,
        "deltaPercent": 475.7414924010719,
        "feedToLeftStatic": 52.27597639317047,
        "maxMouthErr": 1.6846524175662125e-12,
        "feedStaticBar": 40.76455556127792,
        "feedTotalToStaticBar": 45.703500670227356,
        "feedAdjacentBar": [
          43.49607604106651,
          40.539188790541196
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 86.20783791362857,
        "branchKg": [
          -6.628986592789993e-8,
          4.564999591830866
        ],
        "yProxy_min_median_max": [
          230.9077441964749,
          4204.8985872753565,
          36753.39769126111
        ],
        "drift": 1.2909077587945461
      },
      {
        "step": 1600,
        "cells": 16785,
        "CPU": 97.59,
        "residuals": {
          "Ux": 0.000317420141812,
          "Uy": 0.00034708179488,
          "Uz": 0.000120169373612,
          "p": 0.00243100921847,
          "omega": 0.000226107650214,
          "k": 0.000718841136564
        },
        "maxRes": 0.00243100921847,
        "out": 0.5731744578346007,
        "balance": 3.3914018443054344e-7,
        "cutIn": [
          1.9441572185652356,
          -5.935982566343222
        ],
        "staticBar": 495.35686470944137,
        "lossBar": 2048.7939024909997,
        "deltaPercent": 1065.633879482432,
        "feedToLeftStatic": 61.87746879994827,
        "maxMouthErr": 1.341149413747189e-12,
        "feedStaticBar": 47.118836647564336,
        "feedTotalToStaticBar": 52.05778175651377,
        "feedAdjacentBar": [
          50.50284489466155,
          46.54191463443292
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 115.23346879029113,
        "branchKg": [
          1.3483795482833292e-8,
          4.564999422763271
        ],
        "yProxy_min_median_max": [
          230.91278656331423,
          3918.361683955084,
          48837.89201013524
        ],
        "drift": 1.024578556291424
      }
    ]
  },
  "runJ": {
    "ended": true,
    "history": [
      {
        "step": 600,
        "cells": 16785,
        "CPU": 35.84,
        "residuals": {
          "Ux": 0.00000168913658002,
          "Uy": 8.79424047092e-7,
          "Uz": 3.093995168e-7,
          "p": 0.0000223785007837,
          "omega": 0.00000479777948696,
          "k": 0.0000124750082618
        },
        "maxRes": 0.0000223785007837,
        "out": 0.5731744578345793,
        "balance": 1.1339302902676401e-8,
        "cutIn": [
          -1.7792447808781642,
          -2.2125807677857336
        ],
        "staticBar": 299.17236136849255,
        "lossBar": 286.29727624234096,
        "deltaPercent": 62.88500487329003,
        "feedToLeftStatic": 37.39532057587248,
        "maxMouthErr": 1.5500933869816436e-12,
        "feedStaticBar": 32.598999664607696,
        "feedTotalToStaticBar": 37.53794477355712,
        "feedAdjacentBar": [
          35.02000848861621,
          32.49065007189063
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 48.90851039866968,
        "branchKg": [
          -1.034896193648473e-9,
          4.565000006124352
        ],
        "yProxy_min_median_max": [
          230.90390342011494,
          4750.603605047238,
          11745.99683067816
        ]
      },
      {
        "step": 1200,
        "cells": 16785,
        "CPU": 68.47,
        "residuals": {
          "Ux": 0.00000205519806886,
          "Uy": 0.00000101130228383,
          "Uz": 3.90720104695e-7,
          "p": 0.0000171364826301,
          "omega": 0.000003536928251,
          "k": 0.00000874632230861
        },
        "maxRes": 0.0000171364826301,
        "out": 0.5731744578346221,
        "balance": 7.608716569924303e-9,
        "cutIn": [
          -1.77923445619972,
          -2.2125910816036143
        ],
        "staticBar": 299.176567478194,
        "lossBar": 286.3003445521101,
        "deltaPercent": 62.88675054708148,
        "feedToLeftStatic": 37.39590697032735,
        "maxMouthErr": 1.5503154315865686e-12,
        "feedStaticBar": 32.598969128216915,
        "feedTotalToStaticBar": 37.537914237166355,
        "feedAdjacentBar": [
          35.02002185849321,
          32.490585228295
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 48.90837091192128,
        "branchKg": [
          3.5785492005935725e-10,
          4.564999997330437
        ],
        "yProxy_min_median_max": [
          230.90564494176266,
          4750.603373767981,
          11745.930706386584
        ],
        "drift": 0.000010717216067934743
      },
      {
        "step": 1800,
        "cells": 16785,
        "CPU": 104.49,
        "residuals": {
          "Ux": 0.00000311740091074,
          "Uy": 0.00000111509030351,
          "Uz": 5.40174112743e-7,
          "p": 0.0000166201081099,
          "omega": 0.0000194816930584,
          "k": 0.0000102500652133
        },
        "maxRes": 0.0000194816930584,
        "out": 0.5731744578344938,
        "balance": 2.5625753236796893e-9,
        "cutIn": [
          -1.779241262828173,
          -2.212584280805214
        ],
        "staticBar": 299.1728234138381,
        "lossBar": 286.29500861005397,
        "deltaPercent": 62.88371473423957,
        "feedToLeftStatic": 37.39541070831969,
        "maxMouthErr": 1.727173959409356e-12,
        "feedStaticBar": 32.59898725611617,
        "feedTotalToStaticBar": 37.53793236506561,
        "feedAdjacentBar": [
          35.02001018919739,
          32.49062623570066
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 48.90845371809638,
        "branchKg": [
          6.749322933758656e-10,
          4.565000002149314
        ],
        "yProxy_min_median_max": [
          230.90561999165368,
          4750.603377869721,
          11745.932202150929
        ],
        "drift": -0.000018637567707036062
      },
      {
        "step": 2400,
        "cells": 16785,
        "CPU": 142.09,
        "residuals": {
          "Ux": 0.00000109909810878,
          "Uy": 6.48987818489e-7,
          "Uz": 2.29808207912e-7,
          "p": 0.0000214320561885,
          "omega": 0.00000459658160782,
          "k": 0.0000115999539961
        },
        "maxRes": 0.0000214320561885,
        "out": 0.5731744578345793,
        "balance": 1.2540604575281523e-8,
        "cutIn": [
          -1.7792381845873462,
          -2.212587364765107
        ],
        "staticBar": 299.1728158728843,
        "lossBar": 286.29735643241827,
        "deltaPercent": 62.885050496361615,
        "feedToLeftStatic": 37.39538233533968,
        "maxMouthErr": 1.5574208589441696e-12,
        "feedStaticBar": 32.59902192347957,
        "feedTotalToStaticBar": 37.53796703242899,
        "feedAdjacentBar": [
          35.020032576005256,
          32.49067039696275
        ],
        "networkFeedBar": 21.89196546075914,
        "feedDeltaPercent": 48.90861207465631,
        "branchKg": [
          -1.1603948628449604e-9,
          4.565000006748217
        ],
        "yProxy_min_median_max": [
          230.90562858318032,
          4750.603385587756,
          11745.933862457114
        ],
        "drift": 0.000008200710084782514
      }
    ]
  },
  "runE": {
    "ended": true,
    "history": [
      {
        "step": 400,
        "cells": 16785,
        "CPU": 25.92,
        "residuals": {
          "Ux": 0.000039131480974,
          "Uy": 0.0000223291200408,
          "Uz": 0.00000923086220633,
          "p": 0.000280417054062,
          "omega": 0.0000565259185523,
          "k": 0.000118068344757
        },
        "maxRes": 0.000280417054062,
        "out": 0.4320549091374267,
        "balance": 2.3419780520443595e-7,
        "cutIn": [
          -3.342949464558219,
          -3.1076093662876776
        ],
        "staticBar": 1368.7487337396497,
        "lossBar": 1329.1608973337081,
        "deltaPercent": 67.39359229971156,
        "feedToLeftStatic": 85.78195399316219,
        "maxMouthErr": 2.1007640071957212e-12,
        "feedStaticBar": 73.73321900920513,
        "feedTotalToStaticBar": 84.96010837063154,
        "feedAdjacentBar": [
          79.41821867536021,
          73.26657800105521
        ],
        "networkFeedBar": 49.76339455305321,
        "feedDeltaPercent": 48.16758316315715,
        "branchKg": [
          -2.3836862450318988e-9,
          6.882613679868589
        ],
        "yProxy_min_median_max": [
          234.70695601725663,
          6782.584143876548,
          17682.695551263725
        ]
      },
      {
        "step": 800,
        "cells": 16785,
        "CPU": 51.62,
        "residuals": {
          "Ux": 0.0000378431430105,
          "Uy": 0.0000277088758189,
          "Uz": 0.00000858100303722,
          "p": 0.000247325070916,
          "omega": 0.0000526070870908,
          "k": 0.000122110561286
        },
        "maxRes": 0.000247325070916,
        "out": 0.4320549091373626,
        "balance": 1.6042205854039225e-7,
        "cutIn": [
          -3.40752751886903,
          -3.043031343852104
        ],
        "staticBar": 1370.392396792791,
        "lossBar": 1348.172176826275,
        "deltaPercent": 69.78785952112804,
        "feedToLeftStatic": 85.88786431764528,
        "maxMouthErr": 1.954991724062438e-12,
        "feedStaticBar": 73.64025518894601,
        "feedTotalToStaticBar": 84.86714455037246,
        "feedAdjacentBar": [
          79.34990728227905,
          73.08307734883566
        ],
        "networkFeedBar": 49.76339455305321,
        "feedDeltaPercent": 47.98077150954294,
        "branchKg": [
          5.596491549872571e-9,
          6.882613760317488
        ],
        "yProxy_min_median_max": [
          234.70695590599215,
          6833.177791754297,
          19478.053905992154
        ],
        "drift": 0.014303219069040862
      },
      {
        "step": 1200,
        "cells": 16785,
        "CPU": 78.08,
        "residuals": {
          "Ux": 0.0000460983144129,
          "Uy": 0.0000341459392531,
          "Uz": 0.0000107687592354,
          "p": 0.00029483135901,
          "omega": 0.0000471464037571,
          "k": 0.000138082554974
        },
        "maxRes": 0.00029483135901,
        "out": 0.4320549091373582,
        "balance": 9.691460086607844e-7,
        "cutIn": [
          -3.543469459196752,
          -2.907089891559815
        ],
        "staticBar": 1372.1828971173054,
        "lossBar": 1380.6814850452135,
        "deltaPercent": 73.8820590246366,
        "feedToLeftStatic": 86.0051406966267,
        "maxMouthErr": 1.954991724062438e-12,
        "feedStaticBar": 73.47536186146463,
        "feedTotalToStaticBar": 84.70225122289102,
        "feedAdjacentBar": [
          79.23991584326946,
          72.64798843857824
        ],
        "networkFeedBar": 49.76339455305321,
        "feedDeltaPercent": 47.649416848225414,
        "branchKg": [
          -1.310698630077438e-8,
          6.882613942475453
        ],
        "yProxy_min_median_max": [
          234.70695578888163,
          6923.580741136647,
          22382.694116875242
        ],
        "drift": 0.024113617516917207
      },
      {
        "step": 1600,
        "cells": 16785,
        "CPU": 105.04,
        "residuals": {
          "Ux": 0.0000544596441427,
          "Uy": 0.0000367056280785,
          "Uz": 0.0000136842994304,
          "p": 0.000328976741735,
          "omega": 0.000111807790692,
          "k": 0.00017184269018
        },
        "maxRes": 0.000328976741735,
        "out": 0.4320549091372729,
        "balance": 3.219192988651805e-7,
        "cutIn": [
          -3.5823629404754502,
          -2.868195852470098
        ],
        "staticBar": 1369.9375115516107,
        "lossBar": 1395.0254364759094,
        "deltaPercent": 75.68852621952122,
        "feedToLeftStatic": 85.87354537531974,
        "maxMouthErr": 2.1007640071957212e-12,
        "feedStaticBar": 73.33184911290556,
        "feedTotalToStaticBar": 84.55873847433195,
        "feedAdjacentBar": [
          79.18212911333035,
          72.2725700944464
        ],
        "networkFeedBar": 49.76339455305321,
        "feedDeltaPercent": 47.36102665730692,
        "branchKg": [
          -1.3656566500913527e-8,
          6.8826137872675055
        ],
        "yProxy_min_median_max": [
          234.7069558990146,
          6959.860077066105,
          23382.205927799358
        ],
        "drift": 0.010389037287789948
      }
    ]
  },
  "runH": {
    "ended": true,
    "history": [
      {
        "step": 1,
        "cells": 904909,
        "CPU": 21.17,
        "residuals": {
          "Ux": 1,
          "Uy": 1,
          "Uz": 1,
          "p": 1,
          "omega": 0.0478343696409,
          "k": 0.999999999523
        },
        "maxRes": 1,
        "out": 0.5706223187125278,
        "balance": 0.0031737174864297415,
        "cutIn": [
          0.19154946390317357,
          -0.0001366766365384145
        ],
        "staticBar": 5.151227882096989,
        "lossBar": 4.70362202352986,
        "deltaPercent": 4269.07499319964,
        "feedToLeftStatic": 5.707754234644294,
        "maxMouthErr": 5.548894677076532e-13,
        "feedStaticBar": 5.597978858382388,
        "feedTotalToStaticBar": 5.6332851504075565,
        "feedAdjacentBar": [
          5.61452210067614,
          5.610330433535415
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 3570.5514854970666
      },
      {
        "step": 2,
        "cells": 904909,
        "CPU": 32.72,
        "residuals": {
          "Ux": 0.371836684415,
          "Uy": 0.30001671827,
          "Uz": 0.245892543794,
          "p": 0.0277918274872,
          "omega": 0.0305405279553,
          "k": 0.465451265699
        },
        "maxRes": 0.465451265699,
        "out": 0.5706223187125278,
        "balance": 0.025551549024180883,
        "cutIn": [
          0.2081581457415862,
          -0.0039760683551212615
        ],
        "staticBar": 20.46778908098942,
        "lossBar": 20.020881505363246,
        "deltaPercent": 18496.88816178544,
        "feedToLeftStatic": 20.384291974434664,
        "maxMouthErr": 5.548894677076532e-13,
        "feedStaticBar": 20.180664092209952,
        "feedTotalToStaticBar": 20.215970384235117,
        "feedAdjacentBar": [
          20.208417727728346,
          20.21682407218995
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 13132.305522386929,
        "drift": 3.2564817932242054
      },
      {
        "step": 3,
        "cells": 904909,
        "CPU": 42.1,
        "residuals": {
          "Ux": 0.377000023627,
          "Uy": 0.35528821253,
          "Uz": 0.340819296616,
          "p": 0.0115766453399,
          "omega": 0.033619250521,
          "k": 0.418068741733
        },
        "maxRes": 0.418068741733,
        "out": 0.5706223187125278,
        "balance": 0.03417347154314346,
        "cutIn": [
          0.18073822537137946,
          -0.010636577706194542
        ],
        "staticBar": 19.51379639894326,
        "lossBar": 19.06852981561188,
        "deltaPercent": 17612.27287348012,
        "feedToLeftStatic": 17.980347385329207,
        "maxMouthErr": 5.548894677076532e-13,
        "feedStaticBar": 17.84103034918426,
        "feedTotalToStaticBar": 17.87633664120943,
        "feedAdjacentBar": [
          17.862958737494306,
          17.87005327107853
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 11598.225753914283,
        "drift": -0.04756791999873977
      },
      {
        "step": 4,
        "cells": 904909,
        "CPU": 53.13,
        "residuals": {
          "Ux": 0.386967952533,
          "Uy": 0.20620535186,
          "Uz": 0.196301902123,
          "p": 0.0138179731701,
          "omega": 0.0421000390029,
          "k": 0.314562083005
        },
        "maxRes": 0.386967952533,
        "out": 0.5706223187125278,
        "balance": 0.04470565317109558,
        "cutIn": [
          0.17732167356856082,
          -0.013229923805019467
        ],
        "staticBar": 8.394107129245269,
        "lossBar": 7.9103925457009145,
        "deltaPercent": 7247.762657144405,
        "feedToLeftStatic": 5.678800615381245,
        "maxMouthErr": 5.548894677076532e-13,
        "feedStaticBar": 5.664333646324694,
        "feedTotalToStaticBar": 5.699639938349863,
        "feedAdjacentBar": [
          5.675220937089838,
          5.670492706386634
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 3614.0598072705175,
        "drift": -0.585159809267284
      }
    ]
  },
  "runG": {
    "ended": true,
    "history": [
      {
        "step": 1,
        "cells": 3074495,
        "CPU": 64.75,
        "residuals": {
          "Ux": 1,
          "Uy": 1,
          "Uz": 1,
          "p": 1,
          "omega": 0.0473115906286,
          "k": 0.999999997326
        },
        "maxRes": 1,
        "out": 0.5706223187125059,
        "balance": 0.00015652506118279876,
        "cutIn": [
          0.19075352062093792,
          -0.001062410691894923
        ],
        "staticBar": 11.751052422854844,
        "lossBar": 11.303422530569883,
        "deltaPercent": 10399.462003713606,
        "feedToLeftStatic": 13.077190736938713,
        "maxMouthErr": 9.059419880941277e-14,
        "feedStaticBar": 12.82698986353996,
        "feedTotalToStaticBar": 12.862489064020835,
        "feedAdjacentBar": [
          12.864569483242889,
          12.855262002022437
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 8310.558147709304
      },
      {
        "step": 2,
        "cells": 3074495,
        "CPU": 97.06,
        "residuals": {
          "Ux": 0.445966741074,
          "Uy": 0.364590466791,
          "Uz": 0.313501230053,
          "p": 0.0154448834714,
          "omega": 0.0292298466543,
          "k": 0.561569544495
        },
        "maxRes": 0.561569544495,
        "out": 0.5706223187125059,
        "balance": 0.001656118756668821,
        "cutIn": [
          0.19585160062439966,
          -0.005304789063711825
        ],
        "staticBar": 33.02187988663687,
        "lossBar": 32.57509982261232,
        "deltaPercent": 30158.182592901117,
        "feedToLeftStatic": 33.66117899816846,
        "maxMouthErr": 9.059419880941277e-14,
        "feedStaticBar": 33.281482326335144,
        "feedTotalToStaticBar": 33.31698152681602,
        "feedAdjacentBar": [
          33.33410088371899,
          33.34156397931837
        ],
        "networkFeedBar": 0.15251056634134935,
        "feedDeltaPercent": 21722.41081699512,
        "drift": 1.8818793365030468
      }
    ]
  }
}
```
