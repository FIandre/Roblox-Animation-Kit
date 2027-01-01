import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from fight import *
for a,b,_ in CONTACT:
 for q in sorted({a,(a+b)//2,b}):
  g,x,s,u,p=gap(q,fix(q));print(q,'gap %.2f'%g.length,'on blade %.2f'%(.2+.8*s),'on shaft %.2f'%u,'armerr %.2f'%pose(q)[2],'at',[round(v,1) for v in x],'dist %.1f'%((pos(A,q)-pos(B,q)).length),'tipA to B axis %.1f'%((p['A_tip']-pos(B,q)).xy.length),'tipB to A axis %.1f'%((p['B_tip']-pos(A,q)).xy.length))
print('floor',final(72)[1]['B_tip'])
w=[(f,round(final(story(f))[2],2)) for f in range(NF)];print('ARM REACH ERR',[x for x in w if x[1]>.12])
