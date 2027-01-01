import json,numpy as np
s,t=json.load(open('Work/SP3-sites.json')),json.load(open('Work/SP4-sites.json'));u=set();out=[]
for i,p in enumerate(s):
    q=[(float(np.linalg.norm(np.subtract(p['p'],b['p'])))+99*abs(p['t']-b['t']),j) for j,b in enumerate(t) if b['kind']==p['kind'] and j not in u]
    d,j=min(q) if q else (999,-1);u.add(j);b=t[j]
    if d>1e-6 or any(p.get(k)!=b.get(k) for k in p if k not in 'pnd'):out.append((i,p['kind'],round(p['t']/(12/29),2),round(d,2),[round(x) for x in p['p']],[round(x) for x in b['p']]))
print('same sites' if not out else out)
