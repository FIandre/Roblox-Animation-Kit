# touch.py ID : staff against Frieren, bodies against each other, all frames (mesh data from the bake)
import sys,json,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
c=Path(__file__).resolve().parents[1];id=sys.argv[1];J=json.loads((c/'Work'/(id+'.json')).read_text(encoding='utf8'));raw=np.memmap(c/'Work'/(id+'.bin'),mode='r',dtype=np.uint8)
def get(f):
    o=J['frames'][f]['p'];r={}
    for m in J['meshes']:
        k=np.ndarray((4,4),'f4',raw,o);v=np.ndarray((m['count'],3),'f4',raw,o+64) if m['live'] else np.ndarray((m['count'],3),'f4',raw,m['p'])
        r[m['key']]=v@k[:3,:3]+k[3,:3];o+=64+(m['count']*24 if m['live'] else 0)
    return r
N=len(J['frames'])
def one(f):
    r=get(f);g=np.array(J['frames'][f]['hands'][0]);tip=np.array(J['frames'][f]['top']);d=(tip-g)/np.linalg.norm(tip-g)
    s=np.concatenate([np.arange(-2.85,-.5,.12),np.arange(.5,2.9,.12)]);ax=g+d*s[:,None];T=cKDTree(ax);lo={}
    for k in('F.Coat','F.Hair','F.Face','F.Head'):lo[k]=float(T.query(r[k])[0].min())
    F=np.concatenate([v for k,v in r.items() if k[0]=='F' and 'staff' not in k]);B=np.concatenate([v for k,v in r.items() if k[0]=='B']);b=None
    if np.linalg.norm(F.mean(0)-B.mean(0))<12:
        t=cKDTree(B);q=t.query(F)[0];b=(f,round(float(q.min()),2),round(float(t.query(ax)[0].min()),2),int((q<.12).sum()))
    return lo,b
def runs(l):
    o=[]
    for i in l:
        if o and i==o[-1][1]+1:o[-1][1]=i
        else:o.append([i,i])
    return o
def main():
  from multiprocessing import Pool
  with Pool(4) as p:r=p.map(one,range(N),16)
  low={k:[x[0][k] for x in r] for k in r[0][0]};bb=[x[1] for x in r if x[1]]
  for k,v in low.items():print(k,'shaft gap min %.2f @%d'%(min(v),int(np.argmin(v))),'below .10:',runs([i for i,x in enumerate(v) if x<.10]))
  print('close bodies (frame, body gap, staff to femme, touching points)');print([x for x in bb if x[1]<.6 or x[2]<.4][::4]);h=json.loads((c/'Work'/(id+'-time.json')).read_text(encoding='utf8'))['hold'];print('at hits',[x for x in bb if h[x[0]] and not h[x[0]-1]])
if __name__=='__main__':main()
