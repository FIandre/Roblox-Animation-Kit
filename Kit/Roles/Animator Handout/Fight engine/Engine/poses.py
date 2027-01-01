# poses.py NAME FORMAT f1,f2.. : enlarged crops of both bodies from full-size stills, to judge a pose
import sys,json,numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
c=Path(__file__).resolve().parents[1];name,fmt,fr=sys.argv[1:4];fr=[int(x) for x in fr.split(',')]
J=json.loads((c/'Work'/(name+'.json')).read_text())['frames'];C=json.loads((c/'Work'/(name+'-cam.json')).read_text())[fmt];S=420;out=[]
for f in fr:
    p=c/'Checks'/f'{name}-poses-{f:03d}.png';im=Image.open(p).convert('RGB');W,H=im.size;k=J[f];m=np.array(C[f]['cam']).reshape(4,4);t=np.tan(np.radians(C[f]['angle']/2))
    q=(np.array(k['feet']+k['eyes']+k['hands']+[k['top']])-m[3,:3])@m[:3,:3].T;x=(q[:,0]/-q[:,2]/t/(W/H)*.5+.5)*W;y=(.5-q[:,1]/-q[:,2]/t*.5)*H;p.unlink()
    e=np.array(k['eyes']);ft=np.array(k['feet']);up=[(e[j]-ft[2*j:2*j+2].mean(0)) for j in (0,1)];hd=(np.array([e[j]+up[j]/np.linalg.norm(up[j])*1.7 for j in (0,1)])-m[3,:3])@m[:3,:3].T   # above the head
    q=np.vstack([q,hd]);x=np.append(x,(hd[:,0]/-hd[:,2]/t/(W/H)*.5+.5)*W);y=np.append(y,(.5-hd[:,1]/-hd[:,2]/t*.5)*H)
    for who,i in (('Frieren',[0,1,4,6,8,len(q)-2]),('femme',[2,3,5,7,len(q)-1])):
        if (q[i,2]>=0).any():continue
        r=max(np.ptp(x[i]),np.ptp(y[i]))*.62+22;cx,cy=(x[i].min()+x[i].max())/2,(y[i].min()+y[i].max())/2
        g=im.crop([int(v) for v in(cx-r,cy-r,cx+r,cy+r)]).resize((S,S),3);ImageDraw.Draw(g).text((6,6),f'{f} {who}',fill='yellow');out.append(g)
col=min(4,len(out));s=Image.new('RGB',(S*col,S*-(-len(out)//col)))
for i,g in enumerate(out):s.paste(g,(S*(i%col),S*(i//col)))
s.save(c/'Checks'/f'{name}-poses.jpg',quality=90);print('PICTURE Checks/'+f'{name}-poses.jpg')
