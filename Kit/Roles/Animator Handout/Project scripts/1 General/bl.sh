cd "$PROJECT/World Builder/Moonrise/Motion"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python Animation/Build/$1.py -- "$(cygpath -m "$PWD/Animation/Build")" "${@:2}" 2>&1 | grep -vE "^$|Blender 5|quit"
