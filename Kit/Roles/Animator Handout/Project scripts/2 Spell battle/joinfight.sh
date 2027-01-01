# joinfight.sh SONGFILM OUT : the introduction IN2 v03 (53 s) followed by the spell battle, 720 x 1280; film picture 1590 = picture 0 of the battle
set -e
cd "$(dirname "$0")/.."; FF="ffmpeg"
"$FF" -v error -y -i "Introduction 2/Preview/Moonrise - Introduction, animation v03.mp4" -i "$1" -filter_complex "[0:v]setsar=1,fps=30,format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]scale=720:1280:flags=lanczos,setsar=1,fps=30,format=yuv420p,setpts=PTS-STARTPTS[b];[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:53,asetpts=PTS-STARTPTS[c];[1:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[d];[a][c][b][d]concat=n=2:v=1:a=1[v][s]" -map "[v]" -map "[s]" -c:v libx264 -preset medium -crf ${3:-21} -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$2"
