# fallmap.sh ID : all parts of the fall at the same time, then the block file for the film
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; L="${2:-Work}"
for j in early-yard early-east early-nw early-ne last-0 last-1 last-2 last-3 last-4 last-5; do "$B" -b -t 2 --factory-startup --python-exit-code 1 --python Build/fallmap.py -- "$(cygpath -m "$PWD")" $1 $j > "$L/fall-$j.log" 2>&1 & done; wait
grep -h "done\|nothing\|Error" "$L"/fall-*.log | cut -c1-260; python Build/blockmap.py $1
