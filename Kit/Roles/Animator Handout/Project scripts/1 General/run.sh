cd "$PROJECT/World Builder/Moonrise/Motion"
time "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python Animation/Build/BG1.py -- "$(cygpath -m "$PWD/Animation/Build")" 2>&1 | grep -vE "^$|Blender 5|quit" | tail -30
time python Animation/Build/stage.py BG1 && node Animation/Build/record.cjs BG1 proof 1280 $1 $2 2>&1 | tail -12
cd Animation/Checks; FF="${FFMPEG:-ffmpeg}"
rm -f l.txt; for i in ${1//,/ }; do echo "file 'BG1-$2-$(printf %03d $i).png'" >> l.txt; done
"$FF" -loglevel error -y -f concat -i l.txt -vf "scale=640:-1,tile=4x4:padding=4" -frames:v 1 -q:v 3 BG1-$2.jpg
