#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${1:-} != --installed ]]; then
  python3.12 -m venv .env
  source .env/bin/activate
  python -m pip install -r source/requirements.txt
  npm ci --prefix source
fi
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
(
 cd source
 python reconstruct.py
 python thermal.py >../verification.json
 python fit.py
 python blind.py
 python score.py
 python probes.py
 python thermal.py all
 node check-network.js >../network-checks.json
 node curves.js
 node check-display.js >../display-check.json
 node contrast-test.js
 python contrast-check.py
 node fixed-skin.js
 python curves.py
 python search.py
 python power.py
 python crossover.py
 python promote.py
 python sectors.py
 python compare-sector.py ../review/engine.npz
 python contour-test.py
 python second.py geometry.json --grid --splits >../review/second.log
 if test -f cycle.py; then python cycle.py; fi
 python build.py
)
if [[ ${SKIP_PHOTOS:-0} != 1 ]]; then
 python source/photos.py --side --fractures --width 714 --height 940 --samples 152 --batch 76 --bell review/bell.npz --angle -.56 --rise -.37 --exposure 1.12 --output one.png
 python source/photos.py --side --macro --width 692 --height 520 --samples 120 --batch 30 --exposure .69 --output groove.png
 python source/poster.py
fi
if [[ ${SST:-0} == 1 ]]; then bash source/sector/audit.sh; fi
