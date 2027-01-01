# shot.sh ID suffix frames columns : stage once per new take, capture, contact sheet
cd "$PROJECT/World Builder/Moonrise/Motion"
node Animation/Build/record.cjs $1 proof ${5:-960} $3 $2 2>&1 | grep -vE "^captured" | tail -12
cd Animation/Checks; FF="${FFMPEG:-ffmpeg}"
rm -f l.txt; n=0; for i in ${3//,/ }; do echo "file '$1-$2-$(printf %03d $i).png'" >> l.txt; n=$((n+1)); done
"$FF" -loglevel error -y -f concat -i l.txt -vf "scale=${6:-640}:-1,tile=${4}x$(((n+$4-1)/$4)):padding=4" -frames:v 1 -q:v 3 $1-$2.jpg
rm -f $1-$2-*.png l.txt
