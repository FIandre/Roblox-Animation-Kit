# close.py ID suffix f1,f2.. columns : crop both bodies out of 1920 px stills for a pose check
import sys,json,numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
c=Path(__file__).resolve().parents[1];id,suf,fr,col=sys.argv[1:5];fr=[int(x) for x in fr.split(',')];col=int(col)
J=json.loads((c/'Work'/(id+'.json')).read_text())['frames'];S=420;out=[]
for f in fr:
    p=c/'Checks'/f'{id}-{suf}-{f:03d}.png';im=Image.open(p).convert('RGB');W,H=im.size;k=J[f];m=np.array(k['cam']).reshape(4,4);t=np.tan(np.radians(k['angle']/2))
    pts=np.array(k['feet']+k['eyes']+k['hands']+[k['top']]);q=(pts-m[3,:3])@m[:3,:3].T;x=(q[:,0]/-q[:,2]/t/(W/H)*.5+.5)*W;y=(.5-q[:,1]/-q[:,2]/t*.5)*H
    F=[0,1,4,6,8];B=[2,3,5,7]
    def box(i):
        a,b,c_,d=x[i].min(),x[i].max(),y[i].min(),y[i].max();r=max(b-a,d-c_)*.62+22;return (a+b)/2,(c_+d)/2,r
    allb=box(F+B)
    use=[allb] if allb[2]<230 else [box(F),box(B)]
    for cx,cy,r in use:
        g=im.crop([int(v) for v in(cx-r,cy-r,cx+r,cy+r)]).resize((S,S),3);ImageDraw.Draw(g).text((6,6),str(f),fill='yellow');out.append(g)
R=(len(out)+col-1)//col;sheet=Image.new('RGB',(S*col,S*R))
for i,g in enumerate(out):sheet.paste(g,(S*(i%col),S*(i//col)))
sheet.save(c/'Checks'/f'{id}-{suf}.jpg',quality=90)
for f in fr:(c/'Checks'/f'{id}-{suf}-{f:03d}.png').unlink()
