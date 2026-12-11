#!/bin/sh
# ROADMAP 2.421: stream the four records once, read-only. Output in the scratchpad dir given as $1.
S=$1
R=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records
H=$(dirname "$0")
python3 $H/extract_arcs.py $R/beethoven5-litolff-mvt1-whole-20261210-night.record.json $S/lit_tag.json 2,4,6,8,9,10,11,16
python3 $H/extract_arcs.py $R/beethoven5-litolff-mvt1-whole-20261208-night.record.json $S/lit_base.json 2,4,6,8,9,10,11,16
python3 $H/extract_arcs.py $R/brahms1-breitkopf-mvt1-whole-20261210-night.record.json $S/brah_tag.json 0,4,5,8,12,14,19,25
echo done
