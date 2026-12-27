# Two views in the same light

[Most engines are bolted together](https://disco.tangle.tools/posts/c5e4dd04f200109ae092a171d3efae26) by Engine Teams supplies the mesh for the whole view, including the rounded surfaces at the forks. The one-feed cut substitutes the numerical bell surface for two parts of that mesh. It leaves the upper tree in place. The fractures and scars are illustrative.

The macro view uses the throat width, depth and radius from geometry.json and the number of passages there. It unwraps one pitch and some adjoining material. A seeded random field deforms the facets on an approximately 5.8 µm grid. Heights are clipped at 50 µm. A rounded shoulder, isolated crowns and all finer grain shapes are guessed. Equivalent sand grain controls drag in the thermal study. It cannot recover the actual microscopic shape. The copper close-up is an illustration.

Mitsuba 3.7.1 traces camera rays with up to seven bounces in a seven-source studio. GGX reflection uses the renderer’s copper dataset with a guessed diffuse contribution on the groove. Smooth variation in the GGX slope gives the rim a narrow interrupted reflection and a broader lobe on the nickel shell. Nickel-like reflectance targets the approximate pure-metal RGB values from [Metal, motion and light §10](https://github.com/tangle-discovery/rocket-handbook/blob/5be7fa5/handbook/metal-motion-and-light.md). The assumed refractive index of 2 and computed extinction coefficients match normal-incidence reflectance only. Surface slopes, light sizes, lens, focus and the other metals are visual choices. A compressed tone curve and Intel Open Image Denoise suppress Monte Carlo noise. These are path-traced illustrations.

For the renderer use Linux x86-64 with a discoverable LLVM shared library and Python 3.12. If necessary set DRJIT_LIBLLVM_PATH to the absolute path of libLLVM.so. Tested versions are mitsuba 3.7.1, drjit 1.2.0, oidn 0.2.1, Pillow 12.3.0, NumPy 2.4.4 and SciPy 1.17.1. The binary scene files use millimetres in xyz and face indices tri plus the per-face material mat and component part.

Run the following from the directory containing review/ and the source folder (called src here). The first two commands read the embedded geometry and produce the single surviving branch version. The next two create the intact and broken illustrations. The input geometry.json digest for the current illustrations is 11dfcdc8c3c701c705793ab46f4aaf434f954bdc2004a5a0235c8d5849b3e94b.

```
mkdir -p review
(cd review && python ../src/parent.py)
python src/cast.py
python src/photos.py --width 824 --height 1100 --samples 192 --output review/intact.png
python src/photos.py --bell review/bell.npz --width 824 --height 1100 --samples 224 --output review/cut2.png
python src/photos.py --macro --width 896 --height 672 --samples 144 --exposure .59 --output review/macro.png
```

## What changed

The first camera put a white source in the frame. Moving that source clear of the right edge exposed the next problem, a uniform satin sheen across the bell. The revised shader varies its roughness with height and the radial envelope of the cast branches. That leaves a narrow, interrupted highlight on the rolled edge while spreading the reflection across the cast surface. The macro study took several passes to separate lens blur from grain shape. It now includes real relief and several thousand small rounded crowns. They have no role in the heat calculation.

Image software includes [Mitsuba 3](https://github.com/mitsuba-renderer/mitsuba3) and [Open Image Denoise](https://www.openimagedenoise.org/). The display curve uses the coefficients in [Krzysztof Narkowicz's ACES filmic fit](https://knarkowicz.wordpress.com/2016/01/06/aces-filmic-tone-mapping-curve/).

### The oblique view

A second look at the cast fork favoured a lower view to separate the reflection on the branching rib from the rougher metal under it. The alternative studio uses taller sources on opposite sides and a soft reflection from below the lip. A procedural cylindrical normal map adds directional marks to the outer casting. It does not change the underlying triangle positions. Small fittings now use their actual face normals. The oblique views share that second lighting rig. The closer camera exposes the grain relief with a different lens.

```
python src/photos.py --side --bell review/bell.npz --samples 144 --batch 48 --width 620 --height 824 --output review/end.png
python src/photos.py --side --macro --width 692 --height 520 --samples 120 --batch 30 --exposure .69 --output review/macro-side.png
```

### The fracture view

The first oblique image left the cut ends in deep shadow. For the last pass I kept the oblique lights and moved the camera lower to see the exposed edges. The casting retains the parent mesh. Smooth reference normals estimated from the radial profile reduce lengthwise shading streaks on the shell. The exterior fork surfaces use narrower reflected highlights. At the 62 severed ends, only the previously invented annular stubs change. Each now shows an exposed faceted metal edge, dark bore and recess, so the fracture can catch the light. Their angles, chips, bright faces and offsets are illustrative guesses. Those local display surfaces carry no claim about actual damage, structural geometry or life. The flow network uses sealed cuts.

```
python src/photos.py --side --fractures --width 714 --height 940 --samples 152 --batch 76 --bell review/bell.npz --angle -.56 --rise -.37 --exposure 1.12 --output review/final-machine.png
```
