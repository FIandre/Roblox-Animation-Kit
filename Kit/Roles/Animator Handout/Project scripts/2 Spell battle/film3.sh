# film3.sh ID name : records the film in three parts at the same time and joins them without re-encoding
set -e
cd "$(dirname "$0")/.."; id=$1; s=$2; n=$(python -c "import json;print(len(json.load(open('Work/$id-time.json'))['T']))"); a=$((n/3)); b=$((2*n/3)); L=Work/$id-$s
node Build/kitfilm.cjs $id video 1080 1920 0-$((a-1)) ${s}p1 > $L-p1.log 2>&1 & p1=$!
node Build/kitfilm.cjs $id video 1080 1920 $a-$((b-1)) ${s}p2 > $L-p2.log 2>&1 & p2=$!
node Build/kitfilm.cjs $id video 1080 1920 $b-$((n-1)) ${s}p3 > $L-p3.log 2>&1 & p3=$!
wait $p1; wait $p2; wait $p3
printf "file '%s'\n" $id-${s}p1.mp4 $id-${s}p2.mp4 $id-${s}p3.mp4 > $L-list.txt
"ffmpeg" -loglevel error -y -f concat -safe 0 -i $L-list.txt -c copy -movflags +faststart $L.mp4
tail -qn1 $L-p1.log $L-p2.log $L-p3.log; ls -l $L.mp4
