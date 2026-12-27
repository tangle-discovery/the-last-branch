#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
here=$PWD
d=$(mktemp -d ../../review/sector.XXXXXXXX)
cp cuts.js deck.py measure.py "$d"
mkdir "$d/inputs"
cp ../{network.js,evaluate.js,shape.js,geometry.json} ../../table.json "$d/inputs/"
cd "$d"
node cuts.js inputs -2 > transfer.json
python deck.py runA 1 1200 -2 inputs flow
python deck.py runB 1 1200 -2 inputs total
python deck.py runD 1 2000 -2 inputs tight
python deck.py runC 2 1200 -2 inputs total
python deck.py runI 1 1600 10 inputs export
python deck.py runJ 1 2400 10 inputs backflow
python deck.py runE 1 1600 2 inputs export
python measure.py runA runB runD runC runI runJ runE
python deck.py runH 4 4 -2 inputs total 1.05
python deck.py runG 6 2 -2 inputs total
python measure.py runH runG
python -c 'from deck import make,json; print(make(None,json.load(open("transfer.json")),9,0,count=True))'
