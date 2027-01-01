#!/bin/bash
# endstills.sh NAME COLS f,f,f,... [query] : pictures of the ending side by side -> Checks/EN1-NAME.jpg (405x720 each)
cd "$(dirname "$0")/.."; n=$1; c=$2; q=${4:-}
timeout 560 node Build/endfilm.cjs EN1 proof 405 720 $3 x$n $q 2>&1 | grep -iv '^{' | cut -c1-300 | tail -5
python - "$n" "$c" "$3" <<'P'
import sys,glob,os
from PIL import Image,ImageDraw
n,c,fs=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',');I=[]
for f in fs:
 g=[p for p in glob.glob(f'Checks/EN1-x{n}-*.png') if int(p[:-4].split('-')[-1])==int(f)];im=Image.open(g[0]).convert('RGB').resize((324,576));ImageDraw.Draw(im).text((6,4),f,fill=(255,255,120));I.append(im)
r=-(-len(I)//c);S=Image.new('RGB',(324*c,576*r))
for i,m in enumerate(I):S.paste(m,(324*(i%c),576*(i//c)))
S.save(f'Checks/EN1-{n}.jpg',quality=88);[os.remove(p) for p in glob.glob(f'Checks/EN1-x{n}-*.png')];print('ok',S.size)
P
