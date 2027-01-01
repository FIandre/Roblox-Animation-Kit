"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python bake.py 2>&1 | grep -vE "^$|^Blender"
[ -n "$1" ] && node draw.cjs stills $1 ${4:-360} ${5:-640} && python sheet.py ../Work/sheet.jpg $1 ${2:-8} ${3:-230}
