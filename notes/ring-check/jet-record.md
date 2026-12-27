# Evidence for the open ring cut

The original uniform annulus comparison passed, yet matching totals hid local errors when I changed the pressure around the ring. I then located the supplied geometry.json outside the working directory. Adding the actual bore size and using separate pressure faces exposed a second problem. An apparently successful solver exit on the open arc could still leave large flow drift. I checked both the solver logs and the saved fluxes.

**Sources.** Supplied inputs/commission.md, sections The machine and E, establishes 32 limbs, ring bore, slot and lip, required sector scope, 16× case and mesh levels. Section 4 of its numbered checks sets the 10% feed-loss comparison. The original 574-byte geometry.json is printed below. SHA-256 is checked before generation. geometry.json provides the 17.2 mm bore and 450 mm z. Treating its 200 mm exit radius as bore centerline radius is guessed. There is no port intersection here. The supplied prior temperature and pressure loss play no role.

```json
{
 "unit":"mm","tree":[42,33.3,26.5,21,16.7,13.2],"fork":[38,146,236,314,386],"lip":450,"ring":17.2,"slot":10,
 "z":[450,155,38,0,-38,-95,-210],"r":[200,112,54,40,52,68,68],"count":[384,192,96,96,96,192,192],"depth":[2.9,2.35,2,1.95,2,2.2,2.2],"width":1.3,"wall":0.7,
 "mass":9.13,"supply":433,"back":308,"inlet":136,"heat":112,"limit":1000,"peak":968,"loss":86,
 "origin":"Commission, mm bar K kg/s MW/m². Guessed axial profile between named radii, chamber length, count transitions and intermediate depths. z positive downstream from throat. Flow from lip to chamber."
}
```

**Guessed.** One equal linear resistance per twig pitch, opposing reference nodes 0 and 16 at 0.16 and zero, 5,000 graph sweeps with 1e-12 consistency check, sample at nodes 4 and 6. All inlet profiles, properties, mesh densities, solver schemes, time and iteration controls are verification choices. Kinematic pressures have no project calibration. Both sides of the open arc can pass fluid. The total-inlet variant is a separate convention test. The more stable static test constrains the inlet profile using pressureInletUniformVelocity. The other static tests used pressureInletOutletVelocity, different starting speeds and relaxation as in arc.py. Case staticU was a 1,000 iteration precursor to steady.

**Measured by local software.** The mesh and iteration logs are log.checkMesh and log.simpleFoam in each case. The audit reads phi directly at halfway and end. It defines drift as Qhalf/Qend − 1. A negative sign means flow grew. dV compares checkMesh volume to π(0.0086 m)² × 0.200 m × π/8. CPU seconds come from OpenFOAM. Monotonic elapsed seconds and Linux child maximum resident memory in KiB come from arc.py. Resource values cover the largest child so far in that launch. Timings include concurrent jobs. The two large runs intentionally stop early. Their transient iteration values cannot establish physical flow. The 10 million cell level was not tested.

I extracted all four scripts from the draft Markdown, reran the 768-cell annulus and 3,168-cell static bore in a clean directory and compared the final phi files with cmp. Both matched byte for byte. The comparison used serial OpenFOAM on the same machine.

## Capacity logs

Each row gives program, elapsed seconds and largest child RSS in KiB. The first three rows are for 912,384 cells and the next three are for 3,079,296.

```text
blockMesh 9.041102618910372 827556
checkMesh 6.772174880839884 827556
simpleFoam 36.01588734053075 1278936
blockMesh 38.53975341934711 2641108
checkMesh 31.535446109250188 2641108
simpleFoam 93.15323182940483 3829232
```

## Open arc audit

```text
arc1 {"cells": 3168, "steps": 400, "dV": -0.011570785545165885, "pResidual": 0.0142290786915, "maxResidual": 0.0142290786915, "inflow": 0.00061084563851403, "outflow": 0.00061085331603803, "balance": 1.2568681047947791e-05, "drift": -0.561395866168172, "reverseIn": 0, "reverseOut": 0, "CPU_s": 3.04}
static2 {"cells": 3168, "steps": 1500, "dV": -0.011570785545165885, "pResidual": 0.0164169316228, "maxResidual": 0.0164169316228, "inflow": 0.00085094800157493, "outflow": 0.0008509606971869, "balance": 1.4919374564037471e-05, "drift": -0.8123851389669683, "reverseIn": 0, "reverseOut": 0, "CPU_s": 11.85}
staticU {"cells": 3168, "steps": 1000, "dV": -0.011570785545165885, "pResidual": 2.57848890482e-06, "maxResidual": 1.18585967855e-05, "inflow": 0.000101876921371377, "outflow": 0.000101876921292171, "balance": 7.77467645998396e-10, "drift": -0.007197160821106774, "reverseIn": 0, "reverseOut": 0, "CPU_s": 7.63}
arcT {"cells": 3168, "steps": 500, "dV": -0.011570785545165885, "pResidual": 9.59221873399e-11, "maxResidual": 9.59221873399e-11, "inflow": 3.9049005857798e-05, "outflow": 3.9049005858196e-05, "balance": 1.0192245775516803e-11, "drift": 1.5550038383604914e-06, "reverseIn": 0, "reverseOut": 0, "CPU_s": 3.67}
arcTf {"cells": 25344, "steps": 800, "dV": -0.0030141566955863563, "pResidual": 6.17000391788e-08, "maxResidual": 1.5974762494e-07, "inflow": 3.65175546841394e-05, "outflow": 3.65175546805327e-05, "balance": 9.876620167815322e-11, "drift": 0.00048458657883876377, "reverseIn": 0, "reverseOut": 0, "CPU_s": 47.63}
steady {"cells": 3168, "steps": 3000, "dV": -0.011570785545165885, "pResidual": 1.50031002785e-10, "maxResidual": 1.50031002785e-10, "inflow": 0.000101888706750941, "outflow": 0.000101888706750432, "balance": 4.995570938442354e-12, "drift": -1.835049192044913e-06, "reverseIn": 0, "reverseOut": 0, "CPU_s": 27.37}
capacity {"cells": 912384, "steps": 6, "dV": -0.00046985899431428724, "pResidual": 0.92343712736, "maxResidual": 0.92343712736, "inflow": 4.3205652859789664e-05, "outflow": 4.343250854513288e-05, "balance": 0.005250601954318398, "drift": 0.03234484706327412, "reverseIn": 1, "reverseOut": 72, "CPU_s": 35.48}
capacity3 {"cells": 3079296, "steps": 2, "dV": -0.00029333365535411104, "pResidual": 0.986085806668, "maxResidual": 0.986085806668, "inflow": 4.5507651346673364e-05, "outflow": 4.335580906306592e-05, "balance": 0.04728528543947248, "drift": 0.030091168747277575, "reverseIn": 74, "reverseOut": 109, "CPU_s": 90.53}
steady2 {"cells": 25344, "steps": 2400, "dV": -0.0030141566955863563, "pResidual": 1.14957412807e-06, "maxResidual": 5.04062594845e-06, "inflow": 7.89604165939014e-05, "outflow": 7.89604165764674e-05, "balance": 2.2079414965963792e-10, "drift": -0.007929519949727681, "reverseIn": 0, "reverseOut": 0, "CPU_s": 155.66}
```

## Refined annulus audit

```text
{
  "wave2": {
    "cells": 98304,
    "steps": 500,
    "CPU_s": 108.45,
    "residual": {
      "Ux": 3.52394305487e-12,
      "Uy": 6.09151492713e-12,
      "Uz": 1.72729346791e-11,
      "p": 1.68567085078e-10,
      "omega": 9.18683315631e-12,
      "k": 1.02652467952e-11
    },
    "balance": 3.572744460423882e-12,
    "maxOutletDrift": 1.674403786733336e-07,
    "inlet": 0.00735283064586658,
    "outlet": 0.00735283064589285,
    "Q": [
      0.00043523844500754,
      0.00043713119602013,
      0.00044242143785951,
      0.00045028429708505,
      0.00045953890827658,
      0.00046880598860618,
      0.00047668765379464,
      0.00048198749044715,
      0.00048387825670661,
      0.00048198749044749,
      0.00047668765379474,
      0.00046880598860596,
      0.00045953890827662,
      0.00045028429708536,
      0.00044242143785953,
      0.00043713119601976
    ],
    "yProxy": [
      24.43736239817398,
      33.67611999365936
    ]
  },
  "peak2": {
    "cells": 6144,
    "steps": 500,
    "CPU_s": 7.42,
    "residual": {
      "Ux": 1.0296193534e-10,
      "Uy": 1.01309753504e-10,
      "Uz": 6.15395074131e-10,
      "p": 6.00436634368e-10,
      "omega": 1.68762809554e-11,
      "k": 1.53871789916e-10
    },
    "balance": 2.9562542530939716e-13,
    "maxOutletDrift": 9.715166010781928e-06,
    "inlet": 0.00043991497163523003,
    "outlet": 0.0004399149716351,
    "Q": [
      0.0004399149716351
    ],
    "yProxy": [
      24.207323852657115,
      32.40877081344913
    ]
  },
  "trough2": {
    "cells": 6144,
    "steps": 500,
    "CPU_s": 7.83,
    "residual": {
      "Ux": 5.49217594631e-11,
      "Uy": 5.40914003154e-11,
      "Uz": 2.92510264979e-10,
      "p": 3.12233844836e-10,
      "omega": 1.23212260934e-11,
      "k": 7.75137053071e-11
    },
    "balance": 2.5025333170296946e-13,
    "maxOutletDrift": 6.3289086340567735e-06,
    "inlet": 0.00047938211079608,
    "outlet": 0.00047938211079596,
    "Q": [
      0.00047938211079596
    ],
    "yProxy": [
      24.66114902774706,
      34.93747474160536
    ]
  }
}
```

## Local solver test record

I tested how much error can hide when comparing only total ring flow. Agreement on the uniform pair led me to check individual patch flows under a single circumferential pressure wave. This is a standalone numerical test. No hardware inputs used.

- Requested 1/16 gives 22.5° by division. All other numerical test inputs including radii, length, kinematic viscosity, pressure fields, turbulence inlet k and omega, velocity guess, iterations, mesh, schemes and tolerances are guessed. Exact choices are in work/jet.md. No shared layout was on file at generation.
- Source for measurements is each local log.checkMesh, log.simpleFoam and the ASCII phi and k fields, read by audit.py. Recorded CPU times are solver ExecutionTime. The original launches used subprocess cwd and emitted a PWD warning. A later launch uses -case. The optional external yPlus command failed after the first four solves and was removed from the replay. The estimate uses nominal half radial width times Cmu^0.25 times sqrt(k) divided by nu. Cmu = 0.09 is from the written nut patch. It does not verify wall shear.
- Hardware source is /sys/fs/cgroup/cpu.max = 400000 100000 and /sys/fs/cgroup/memory.max = 17179869184. No wall time guarantee or scale-up from CPU seconds. Debian trixie [openfoam and libopenfoam](https://packages.debian.org/trixie/openfoam) 1912.200626-3+b1 downloaded by APT with package dependencies and extracted in workspace. simpleFoam -help confirms incompressible steady solver and patch 200626. No privileges required.
- Same pressure field at both angular ends only when the pattern repeats. [OpenFOAM cyclic documentation](https://doc.openfoam.com/2312/tools/processing/boundary-conditions/rtm/derived/coupled/cyclic/) describes the paired faces. The two pressure extremes in the synthetic ring are compared by Qcut / Qpatch − 1. Uniform comparison uses 16 Qsector / Qring − 1.

## First audit output

```text
{
  "sector": {
    "cells": 768,
    "steps": 300,
    "CPU_s": 1.17,
    "residual": {
      "Ux": 2.12834362888e-12,
      "Uy": 2.14206843459e-12,
      "Uz": 6.91763477785e-13,
      "p": 7.4356230815e-11,
      "omega": 9.65323120123e-12,
      "k": 8.46232981125e-12
    },
    "balance": 3.9069816233396e-12,
    "maxOutletDrift": 7.519885825146844e-09,
    "inlet": 0.0004607117770935,
    "outlet": 0.0004607117770917,
    "Q": [
      0.0004607117770917
    ],
    "yProxy": [
      47.76665174141827,
      64.70721140270274
    ]
  },
  "ring": {
    "cells": 12288,
    "steps": 300,
    "CPU_s": 8.11,
    "residual": {
      "Ux": 4.06864783581e-11,
      "Uy": 4.46765909161e-11,
      "Uz": 1.6177975496e-11,
      "p": 8.45794220549e-11,
      "omega": 8.63018914169e-12,
      "k": 9.78152417677e-12
    },
    "balance": 3.9612256460303295e-12,
    "maxOutletDrift": 7.357962683585129e-09,
    "inlet": 0.0073713884334364,
    "outlet": 0.0073713884334656,
    "Q": [
      0.0004607117770911,
      0.0004607117770921,
      0.0004607117770921,
      0.0004607117770911,
      0.0004607117770911,
      0.0004607117770921,
      0.0004607117770921,
      0.0004607117770911,
      0.0004607117770911,
      0.0004607117770921,
      0.0004607117770921,
      0.0004607117770911,
      0.0004607117770911,
      0.0004607117770921,
      0.0004607117770921,
      0.0004607117770911
    ],
    "yProxy": [
      47.76665174132014,
      64.70721140281138
    ]
  },
  "wave": {
    "cells": 12288,
    "steps": 300,
    "CPU_s": 7.97,
    "residual": {
      "Ux": 2.2595393206e-12,
      "Uy": 4.22471064218e-12,
      "Uz": 6.40852627507e-12,
      "p": 4.18237256637e-11,
      "omega": 6.58507857739e-12,
      "k": 8.28291311244e-12
    },
    "balance": 2.7448615560140067e-12,
    "maxOutletDrift": 1.2031096563447363e-08,
    "inlet": 0.0073629927937847,
    "outlet": 0.00736299279380491,
    "Q": [
      0.00043486975578392,
      0.00043687773354689,
      0.00044239070001868,
      0.00045055052351313,
      0.000460151929331,
      0.0004697739955751,
      0.0004779868957938,
      0.0004835468474135,
      0.0004855657876374,
      0.0004835468474143,
      0.0004779868957932,
      0.0004697739955739,
      0.0004601519293306,
      0.00045055052351415,
      0.00044239070001909,
      0.00043687773354625
    ],
    "yProxy": [
      47.754822881944996,
      64.69285874057603
    ]
  },
  "fine": {
    "cells": 6144,
    "steps": 300,
    "CPU_s": 4.76,
    "residual": {
      "Ux": 1.83191835752e-09,
      "Uy": 1.80274250411e-09,
      "Uz": 1.07866082084e-08,
      "p": 1.00111938004e-08,
      "omega": 2.71131188685e-10,
      "k": 2.6391540738e-09
    },
    "balance": 4.999652942937408e-13,
    "maxOutletDrift": 6.138546536416101e-06,
    "inlet": 0.00046005891512474,
    "outlet": 0.00046005891512497,
    "Q": [
      0.00046005891512497
    ],
    "yProxy": [
      24.44382593464138,
      33.702844731918816
    ]
  },
  "peak": {
    "cells": 768,
    "steps": 300,
    "CPU_s": 1.06,
    "residual": {
      "Ux": 4.07441408307e-12,
      "Uy": 4.10948909265e-12,
      "Uz": 1.98115867618e-12,
      "p": 8.64680957383e-11,
      "omega": 8.9049863197e-12,
      "k": 8.83009378674e-12
    },
    "balance": 2.769409263934651e-12,
    "maxOutletDrift": 4.392681218767791e-08,
    "inlet": 0.000440526617166,
    "outlet": 0.00044052661716478,
    "Q": [
      0.00044052661716478
    ],
    "yProxy": [
      47.34858468066918,
      62.296026733201444
    ]
  },
  "trough": {
    "cells": 768,
    "steps": 300,
    "CPU_s": 1.14,
    "residual": {
      "Ux": 1.05665567237e-12,
      "Uy": 1.07192789055e-12,
      "Uz": 1.07351274907e-12,
      "p": 7.97684291154e-11,
      "omega": 8.51127101231e-12,
      "k": 9.83506990317e-12
    },
    "balance": 1.8746583953497613e-12,
    "maxOutletDrift": 1.4756747934718817e-08,
    "inlet": 0.0004800854521617,
    "outlet": 0.0004800854521626,
    "Q": [
      0.0004800854521626
    ],
    "yProxy": [
      48.14932710744771,
      67.04362163848764
    ]
  }
}
16x sector / ring - 1 2.1715962361668062e-13
fine / sector - 1 -0.0014170724500495169
wave / ring - 1 -0.0011389495664851923
peak / wave patch - 1 0.01300817383968833
trough / wave patch - 1 -0.011286494259542978
```

