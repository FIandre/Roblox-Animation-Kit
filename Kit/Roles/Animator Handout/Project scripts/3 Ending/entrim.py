"""entrim.py : last step after enblocks.py. Takes single loose blocks out of the picture from a given picture on
(they lie on a fighter's foot in the close shot). Works on Work/EN1-blocks.bin only.  python Build/entrim.py"""
import json, os, numpy as np
from pathlib import Path
A=Path(__file__).resolve().parent.parent
GONE={12893:497}                                     # block: first picture of the ending without it (the blast of 497 hides the change)
p=A/'Work'/'EN1-blocks.bin';assert os.stat(p).st_nlink==1,'shared file'
J=json.loads((A/'Work'/'EN1-blocks.json').read_text());T=json.loads((A/'Work'/'EN1-time.json').read_text())
m=np.memmap(p,'u1','r+');f=lambda o,n:np.frombuffer(m,'<f4',n,o)
off,ln=f(J['off'],J['blocks']).astype(int),f(J['len'],J['blocks']).astype(int)
tr=np.ndarray((J['samples'],8),'<f4',m,J['track'])
for r,fr in GONE.items():
 k=round((T['clock0']+T['T'][fr])*30) if isinstance(T['T'],list) else None
 s=tr[off[r]:off[r]+ln[r]];i=max(int(np.searchsorted(s[:,0],k)),1)
 if i>=len(s):i=len(s)-1
 s[i,0]=k if i==len(s)-1 or s[i+1,0]>k else s[i,0];s[i:,3]=-200
 print('block',r,'gone from clock picture',s[i,0],'(',k,') samples',len(s)-i)
m.flush()
