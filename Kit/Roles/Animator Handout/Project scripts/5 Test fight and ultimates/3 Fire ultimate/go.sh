set -e
[ "$1" = bake ] && { "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 7 --python bake.py 2>&1 | grep -vE "^$|^Blender"; exit ${PIPESTATUS[0]}; }
bash wait.sh; node draw.cjs stills $1 ${4:-360} ${5:-640}; python sheet.py ../Work/sheet.jpg $1 ${2:-8} ${3:-230}
