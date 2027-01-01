#!/usr/bin/env python3
"""Measures the camera of a scene against the house style. Needs Python 3 and numpy.

  python camera_check.py SCENE.json [--camera CAMERA.json] [--format 9x16|16x9] [--height 5.6] [--fps 30]

SCENE.json   {"frames":[{"eyes":[[x,y,z],...]}, ...]}     one point near the head per character, z is up
CAMERA.json  {"frames":[{"cam":[16 numbers],"angle":62}, ...]}
             cam = world matrix column by column: right, up, back, position (as three.js, but in a z-up world)
             angle = vertical field of view in degrees
Without --camera it takes NAME-cam.json next to the scene (fight engine) or the camera inside SCENE.json.
HARD CUT = more than 25 degrees or 9 body heights between two pictures. A whip (a very fast turn) whose first
picture is that large is listed too. Look at those pictures: a turn you can follow is allowed, a jump is not.
Exit code 1 = something is listed under TOO CLOSE or HARD CUT.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np

LIMIT=.44                      # largest body share, whole body divided by picture height
STILL=.05                      # picture heights per second; below this the camera counts as nearly still

def spans(mask,least=1):
    out=[];s=None
    for i,v in enumerate([*mask,False]):
        if v and s is None:s=i
        if not v and s is not None:
            if i-s>=least:out.append((s,i-1))
            s=None
    return out
def text(l,most=12):return (', '.join(f'{a}-{b}' if b>a else str(a) for a,b in l[:most])+(f' and {len(l)-most} more' if len(l)>most else '')) or 'none'
def camera(scene,data,given,fmt):
    if given:j=json.loads(given.read_text(encoding='utf8'))
    else:
        near=scene.with_name(scene.stem+'-cam.json');j=json.loads(near.read_text(encoding='utf8')) if near.exists() else data
    l=j.get(fmt) or j.get('frames')
    if not l or 'cam' not in l[0]:sys.exit('No camera found. Give it with --camera.')
    return l
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('scene',type=Path);a.add_argument('--camera',type=Path);a.add_argument('--format',default='9x16',choices=['9x16','16x9']);a.add_argument('--height',type=float,default=5.6,help='body height in scene units');a.add_argument('--fps',type=float,default=30)
    o=a.parse_args()
    if not o.scene.is_file():sys.exit(f'File not found: {o.scene}')
    data=json.loads(o.scene.read_text(encoding='utf8'))
    if not data.get('frames') or 'eyes' not in data['frames'][0]:sys.exit('This file has no motion in it. Give Work/NAME.json, not NAME-cam.json or NAME-time.json.')
    fr=data['frames'];ca=camera(o.scene,data,o.camera,o.format)
    n=min(len(fr),len(ca))
    if len(fr)!=len(ca):print(f'NOTE: {len(fr)} pictures of motion, {len(ca)} of camera. Only the first {n} are checked.')
    if n<2:sys.exit('Too short to check.')
    C=np.array([c['cam'] for c in ca[:n]],float).reshape(n,4,4);lens=np.array([c['angle'] for c in ca[:n]],float)
    right,up,fwd,pos=C[:,0,:3],C[:,1,:3],-C[:,2,:3],C[:,3,:3];tan=np.tan(np.radians(lens)/2);wide=9/16 if o.format=='9x16' else 16/9
    eyes=np.array([f['eyes'] for f in fr[:n]],float)[:,:,:3];v=eyes-pos[:,None];z=(v*fwd[:,None]).sum(2);d=np.maximum(z,.01)*tan[:,None]
    x,y=(v*right[:,None]).sum(2)/d,(v*up[:,None]).sum(2)/d;seen=(z>.1)&(abs(x)<wide)&(abs(y)<1);share=np.where(seen,o.height/(2*d),0);big=share.max(1)
    pitch=np.degrees(np.arcsin(np.clip(-fwd[:,2],-1,1)));tilt=np.degrees(np.arcsin(np.clip(right[:,2]/np.maximum(np.cos(np.radians(pitch)),.05),-1,1)))
    turn=np.degrees(np.arccos(np.clip((fwd[1:]*fwd[:-1]).sum(1),-1,1)));go=np.linalg.norm(np.diff(pos,axis=0),axis=1)/o.height*o.fps
    cuts=np.r_[False,(turn>25)|(go>9*o.fps)]                       # more than 25 degrees or 9 body heights between two pictures
    # how fast a fixed point at the larger body slides or grows in the picture, over .4 s
    k=max(1,round(.2*o.fps));move=np.zeros(n);block=np.cumsum(cuts)
    for i in range(n):
        p,q=max(0,i-k),min(n-1,i+k)
        while block[p]!=block[i]:p+=1
        while block[q]!=block[i]:q-=1
        if p==q:move[i]=np.nan;continue
        w=eyes[i,int(np.argmax(share[i]))];r=[]
        for f in (p,q):e=w-pos[f];dz=e@fwd[f]*tan[f];r.append((np.array([e@right[f],e@up[f]])/max(dz,.01)/2,dz))
        (s0,z0),(s1,z1)=r;move[i]=9 if min(z0,z1)<=0 else (np.hypot(*(s1-s0))+.3*abs(np.log(z1/z0)))*o.fps/(q-p)
    still=np.nan_to_num(move,nan=9)<STILL;v=big>0;pc=lambda a,*p:' / '.join(f'{t:.3g}' for t in np.percentile(a,p))
    print(f'{o.scene.stem}, {n} pictures, {n/o.fps:.1f} s, {o.format}')
    if v.any():print(f'Body share, larger body   low / middle / high / most   {pc(big[v],5,50,95,100)}   (fight .06-.20, never above {LIMIT})')
    print(f'Lens in degrees           low / middle / high          {pc(lens,5,50,95)}   (fight about 62)')
    print(f'Looking down in degrees   low / middle / high          {pc(pitch,5,50,95)}   (fight 10-30)')
    print(f'Tilt in degrees           middle / most                {pc(abs(tilt),50,100)}')
    print(f'Everybody in the picture  {100*seen.all(1).mean():.0f} % of the time | nobody: {text(spans(~seen.any(1)))}')
    print(f'Camera nearly still       {100*still.mean():.1f} % | longer than .5 s: {text(spans(still,round(.5*o.fps)))}')
    high=spans(big>LIMIT);hard=[(i,i) for i in np.flatnonzero(cuts)]
    print(f'TOO CLOSE                 {text(high)}');print(f'HARD CUT                  {text(hard)}')
    print('Result: '+('look at the pictures under TOO CLOSE and HARD CUT (a whip may be listed there too)' if high or hard else 'no strict limit broken. Now look at the pictures.'))
    return 1 if high or hard else 0
if __name__=='__main__':sys.exit(main())
