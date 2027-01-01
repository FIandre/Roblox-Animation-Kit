"""Fit a small monotone decision model to original synthetic blade motion.

A training example is ONE frame interval, measured at 65 times. Labels come
from the maximum projected error of the reconstructed grip and tip. Camera,
motion and duration vary by example. The video studies are never training data.

Run 'python Kit/Studies/train_sampling.py' to verify the supplied fit.
Use --save to write a replacement model. NumPy is needed only for fitting.
"""
import argparse
import json
from pathlib import Path
import numpy as np

BOOK = Path(__file__).resolve().parent
COUNTS = np.array([4,8,16,32])
TOLERANCE = .5


def simulate(seed, n, reverse=False, bank=False, counter=False):
    rng = np.random.default_rng(seed)
    def rand(lo,hi):
        return rng.uniform(lo,hi,(n,1))
    u = np.linspace(0,1,65)[None,:]
    start = rand(-np.pi,np.pi)
    length = rand(1.7,5.2)
    # Vertical and horizontal sweeps, banks and dashes viewed from different distances.
    yaw = start + rand(-1,1) * rand(.05,1.16)**2 * u
    acc = rand(-.29,.29)
    yaw += acc * u*(1-u)
    elevation = rand(-1.2,1.2) + rand(-.4,.4) * u
    if reverse:
        # Reverse the angular acceleration through the frame.
        yaw += rand(-.22,.22)*u*(1-u)*(.5-u)
        elevation += rand(-.16,.16)*u*(1-u)
    if bank:
        # Held back from fitting and tuning. A changing bank and a curved approach.
        elevation += rand(-.12,.12)*np.sin(np.pi*u)
        yaw += rand(-.085,.085)*np.sin(2*np.pi*u+.16)
    if counter:
        # One final challenge set with mixed phase and a changing elevation.
        elevation += rand(-.05,.05)*np.sin(np.pi*u*2+rand(-2,2))
        yaw += rand(-.03,.03)*np.cos(np.pi*u*3+rand(-1,1))
    axis = np.stack([np.cos(yaw)*np.cos(elevation), np.sin(yaw)*np.cos(elevation),
                     np.sin(elevation)],axis=-1)
    x = rand(-3.,3.) + rand(-2.,2.)*u + rand(-.12,.12)*u*(1-u)
    y = rand(-3.,3.) + rand(-1.,1.)*u + rand(-.12,.12)*u*(1-u)
    depth = rand(11.,50.) + rand(-2.,2.)*u
    if bank:
        depth += rand(-.35,.35)*np.sin(u*np.pi)
    wrist = np.stack([x,y,depth],axis=-1)
    tip = wrist + axis*length[:,:,None]
    xyz = np.stack([wrist,tip],axis=2)
    focal = rand(850.,2050.)[:,:,None,None]
    def project(xyz):
        return xyz[...,:2]*(focal/xyz[...,2:])
    target = project(xyz)
    def deviation(a,b):
        mid=project((xyz[:,a:a+1]+xyz[:,b:b+1])*.5)
        i=(a+b)//2
        return np.linalg.norm(target[:,i:i+1]-mid,axis=-1).max(axis=(1,2))
    feature=np.maximum.reduce([deviation(0,64), 4*deviation(0,32), 4*deviation(32,64)])
    errors, probes=[], []
    for count in [1,*COUNTS]:
        indices=np.arange(65)*count/64
        left=np.minimum(indices.astype(int),count-1)
        frac=(indices-left)[None,:,None,None]
        knots=xyz[:,::64//count]
        coarse=knots[:,left]*(1-frac)+knots[:,left+1]*frac
        err=np.linalg.norm(project(coarse)-target,axis=-1)
        errors.append(err.max(axis=(1,2)))
        if count!=1:
            probes.append(np.linalg.norm(project(knots[:,1::2])-project(
                          (knots[:,:-1:2]+knots[:,2::2])*.5),axis=-1).max(axis=(1,2)))
    return feature/TOLERANCE, np.stack(errors,axis=1), np.stack(probes,axis=1)


def fit(x,errors,probes,penalty):
    # For each potential split, compare the extra sampling cost with measured misses.
    # Accept monotone cuts only. Equal features have the same decision.
    order=np.argsort(x)
    x=x[order]
    over=np.maximum(errors[order,1:]/TOLERANCE-1,0)
    loss=COUNTS[None,:]+penalty*((over>0)+np.minimum(over,4))
    cuts=[]
    for j in range(len(COUNTS)-1):
        advantage=np.cumsum(loss[:,j]-loss[:,j+1])
        idx=int(np.argmin(advantage))
        cuts.append([round(float((x[idx]+x[min(idx+1,len(x)-1)])/2),6),int(COUNTS[j])])
    if not all(a[0]<b[0] for a,b in zip(cuts,cuts[1:])):
        raise ValueError('Training sample is too small to resolve the requested levels.')
    return cuts


def measure(x, errors, probes, cuts=None, fixed=None, check=False):
    if fixed is not None:
        choice=np.full(len(x),[1,*COUNTS].index(fixed))
    else:
        choice=1+np.searchsorted([pair[0] for pair in cuts],x,side='left')
    alerts=0
    if check:
        choice[(choice==1)&(probes[:,1]>.9*TOLERANCE)]=2
        for j in range(2,len(COUNTS)+1):
            mask=(choice==j)&(probes[:,j-1]>(2.4 if j==2 else 3)*TOLERANCE)
            if j<len(COUNTS):
                choice[mask]+=1
            else:
                alerts=int(mask.sum())
    residual=errors[np.arange(len(x)),choice]
    return dict(intervals=int(len(x)), over_half_pixel=int(np.sum(residual>TOLERANCE)),
                p95_px=round(float(np.percentile(residual,95)),5),
                worst_px=round(float(np.max(residual)),5),
                **({'review_at_cap':alerts} if check else {}),
                mean_segments=round(float(np.mean(np.array([1,*COUNTS])[choice])),4))


def run():
    train=simulate(162027,8192,reverse=True)
    dev=simulate(182027,2048,reverse=True)
    models=[]
    for cost in (16,32,64,128,256,512):
        cuts=fit(*train,cost)
        stats=measure(*dev,cuts)
        print('dev',cost,stats)
        models.append((stats['over_half_pixel']*16+stats['mean_segments'],cost,cuts))
    _,cost,cuts=min(models)
    blind=simulate(112027,3072,reverse=True)
    model=dict(description='Maximum projected midpoint and scaled quarter errors / tolerance to 3D blade subdivisions.',
               training='Original procedural trajectories only. Each interval evaluated at 65 positions.',
               training_intervals=len(train[0]),validation_intervals=len(dev[0]),penalty=cost,
               bands=cuts,max_steps=int(COUNTS[-1]),tolerance_px=TOLERANCE,
               validation=measure(*dev,cuts),regression_set=measure(*blind,cuts))
    novel=simulate(231777,4096,reverse=True,bank=True)
    model['unseen_banks']=measure(*novel,cuts)
    for k in [1,*COUNTS]:
        model[f'unseen_fixed_{k}']=measure(*novel,fixed=k)
    model['checked_reversals']=measure(*blind,cuts,check=True)
    model['checked_banks']=measure(*novel,cuts,check=True)
    challenge=simulate(611209,4096,reverse=True,bank=True,counter=True)
    model['counter_turn_regression']=measure(*challenge,cuts,check=True)
    unseen=simulate(814017,5120,reverse=True,bank=True,counter=True)
    model['final_challenge']=measure(*unseen,cuts,check=True)
    model['final_fixed_16']=measure(*unseen,fixed=16)
    model['final_fixed_32']=measure(*unseen,fixed=32)
    print(json.dumps(model,indent=2))
    return model


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',action='store_true')
    result=run()
    out=BOOK/'sampling.json'
    if parser.parse_args().save:
        out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    elif result!=json.loads(out.read_text(encoding='utf-8')):
        raise SystemExit('Results differ. Review NumPy version and the reported errors before updating.')
