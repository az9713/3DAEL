"""Offline 3DAEL scene-aware psychometric analysis."""
import argparse,json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.optimize import minimize,brentq
from scipy.special import expit,xlogy,xlog1py
ROOT=Path(__file__).resolve().parent
M=np.array([.2,.4,.6,.8,1.]); GRID=np.linspace(0,1,101)
CURVED={'character','chess','headphones','pendulum','vase'}
TARGET={'floating':'SPA-01','shadow':'LGT-01','roughness':'MAT-01','fov':'CAM-01'}
EPS=1e-10

def from_raw(key_path,judgments_path):
    key=json.loads(Path(key_path).read_text(encoding='utf-8')); ids={t['id']:t for t in key}; j={}
    if len(ids)!=len(key):raise ValueError('duplicate key')
    for line in Path(judgments_path).read_text(encoding='utf-8').splitlines():
        if not line.strip():continue
        r=json.loads(line)
        if r['id'] in j or not r.get('verdicts'):raise ValueError('duplicate or empty judgment')
        j[r['id']]=r['verdicts']
    if set(j)!=set(ids):raise ValueError('ID mismatch')
    scenes=sorted({t['artifact'] for t in key}); mags=[0,*M.tolist()]; h={o:np.zeros((len(scenes),6),int) for o in TARGET}; n={o:a.copy() for o,a in h.items()}; inc=[]
    for tid,t in ids.items():
        o=t['op']; i=scenes.index(t['artifact']); z=mags.index(t['m']); vs=[v['status'] for v in j[tid] if v['id']==TARGET[o]]
        if len(vs)!=1 or vs[0] not in ('PASS','FAIL','INCONCLUSIVE'):raise ValueError('invalid target verdict')
        n[o][i,z]+=1; h[o][i,z]+=vs[0]=='FAIL'
        if vs[0]=='INCONCLUSIVE':inc.append(dict(op=o,scene=t['artifact'],m=t['m'],n=1))
    if len(scenes)!=10 or any(not np.all(a==[15,3,3,3,3,3]) for a in n.values()):raise ValueError('unexpected grid')
    return dict(scenes=scenes,mags=mags,hits={o:a.tolist() for o,a in h.items()},n_per_scene=[15,3,3,3,3,3],inconclusive=inc)

def load(path):
    d=json.loads(Path(path).read_text()); assert len(d['scenes'])==10 and len(set(d['scenes']))==10 and len(CURVED.intersection(d['scenes']))==5
    assert d['mags']==[0,*M.tolist()] and d['n_per_scene']==[15,3,3,3,3,3] and set(d['hits'])==set(TARGET)
    for a in d['hits'].values():
        a=np.asarray(a); assert a.shape==(10,6) and np.all(a>=0) and np.all(a<=d['n_per_scene']) and np.all(a==a.astype(int))
    return d

def pred(f,x):
    x=np.asarray(x)
    if f['alpha'] is None:return np.full(x.shape,f['gamma'],dtype=float)
    return f['gamma']+(f['ceiling']-f['gamma'])*expit((x-f['alpha'])/f['beta'])

def loss(y,n,p):
    p=np.clip(p,EPS,1-EPS); return float(-np.sum(xlogy(y,p)+xlog1py(n-y,-p)))

def fit(h,nscene,kind='free',min_beta=.02):
    h=np.asarray(h,float); g=h[0]/(15*nscene); y=h[1:]; n=3*nscene
    if kind=='free' and np.all(y<=n*g):return dict(gamma=g,ceiling=g,alpha=None,beta=None,nll=loss(y,n,np.full(5,g)),boundary=True)
    fixed=kind=='fixed'; cap=.98 if fixed else 1.; bounds=[(-.5,1.5),(min_beta,2.)]+([] if fixed else [(0.,1.)])
    def fun(t):
        a,b=t[:2]; w=1. if fixed else t[2]; s=expit((M-a)/b); amp=(cap-g)*w; p=g+amp*s; q=np.clip(p,EPS,1-EPS); dl=(n*q-y)/(q*(1-q)); ds=s*(1-s)
        jac=[np.sum(dl*(-amp*ds/b)),np.sum(dl*(-amp*ds*(M-a)/b**2))]
        if not fixed:jac.append(np.sum(dl*(cap-g)*s))
        return loss(y,n,p),np.array(jac)
    starts=[(.5,.12,.75),(.85,.04,.98),(.15,.08,.5)]
    fits=[minimize(fun,np.array(t[:2] if fixed else t),jac=True,bounds=bounds,method='L-BFGS-B',options={'maxiter':150,'ftol':1e-10}) for t in starts]
    good=[r for r in fits if r.success and np.isfinite(r.fun)]
    if not good:raise RuntimeError('optimizer failure')
    r=min(good,key=lambda z:z.fun); a,b=r.x[:2]; w=1 if fixed else r.x[2]; c=g+(cap-g)*w
    if not fixed and w<1e-8:return dict(gamma=g,ceiling=g,alpha=None,beta=None,nll=loss(y,n,np.full(5,g)),boundary=True)
    return dict(gamma=g,ceiling=c,alpha=float(a),beta=float(b),nll=float(r.fun),boundary=bool(any(abs(v-lo)<1e-6 or abs(v-hi)<1e-6 for v,(lo,hi) in zip(r.x,bounds))))

def crossing(fs):
    g=np.mean([f['gamma'] for f in fs]); target=g+(1-g)/2
    # A logistic only approaches its asymptote; floating-point saturation is not a crossing.
    if np.mean([f['ceiling'] for f in fs])<=target:return math.inf
    def fn(x):return np.mean([float(pred(f,x)) for f in fs])-target
    if fn(1)<0:return math.inf
    if fn(0)>=0:return 0.
    return float(brentq(fn,0,1))

def quant(x):return [float(v) for v in np.quantile(x,[.025,.975],method='inverted_cdf')]
def threshold_summary(x):
    a=np.asarray(x); finite=a[np.isfinite(a)]; return {'ci':quant(a),'reached_fraction':len(finite)/len(a),'conditional_ci':quant(finite) if len(finite) else None}
def describe(fs):return {'fits':fs,'m50':crossing(fs),'curve':np.mean([pred(f,GRID) for f in fs],axis=0).tolist(),'nll':sum(f['nll'] for f in fs)}
def run(d,B=1000,seed=3404):
    rng=np.random.default_rng(seed); scenes=d['scenes']; c=np.array([i for i,s in enumerate(scenes) if s in CURVED]); f=np.array([i for i,s in enumerate(scenes) if s not in CURVED]); groups=[c,f]
    draws=np.stack([rng.multinomial(5,[.2]*5,size=B) for _ in groups],axis=1)
    out={'bootstrap':B,'seed':seed,'grid':GRID.tolist(),'scenes':scenes,'groups':[[scenes[i] for i in g] for g in groups],'operators':{}}
    for op,hh in d['hits'].items():
        a=np.asarray(hh); full=a.sum(0)
        @lru_cache(None)
        def cached(h,n,k='free'):return fit(h,n,k)
        def sets(totals):
            allh=sum(totals); b0=cached(tuple(allh),10,'fixed'); b1=cached(tuple(allh),10); bg=[cached(tuple(t),5) for t in totals]
            return {'pooled_fixed':[b0],'pooled_free':[b1],'scene_group':bg,'curved':[bg[0]],'flat':[bg[1]]}
        models={k:describe(fs) for k,fs in sets([a[g].sum(0) for g in groups]).items()}; samples={k:[] for k in models}; curves={k:[] for k in models}; params={k:[] for k in models}; rates=[]; contrasts=[]
        for draw in draws:
            totals=[draw[j]@a[g] for j,g in enumerate(groups)]
            for k,fs in sets(totals).items():
                samples[k].append(crossing(fs)); curves[k].append(np.mean([pred(z,GRID) for z in fs],axis=0)); params[k].append([np.nan if z['alpha'] is None else z['alpha'] for z in fs])
            r=[t[1:].sum()/75 for t in totals]; rates.append(r); contrasts.append(r[0]-r[1])
        for k,m in models.items():
            m['bootstrap_m50']=threshold_summary(samples[k]); m['band']=np.quantile(curves[k],[.025,.975],axis=0).tolist(); m['alpha_ci']=[]
            for col in np.array(params[k]).T:
                finite=col[np.isfinite(col)]; m['alpha_ci'].append({'ci':quant(finite) if len(finite) else None,'identified_fraction':len(finite)/B})
        cv={k:[] for k in ['pooled_fixed','pooled_free','scene_group']}
        for i in range(10):
            tr=np.delete(a,i,axis=0); g=c if i in c else f; sub=a[g[g!=i]]
            for k,z in [('pooled_fixed',fit(tr.sum(0),9,'fixed')),('pooled_free',fit(tr.sum(0),9)),('scene_group',fit(sub.sum(0),4))]:cv[k].append(loss(a[i,1:],3,pred(z,M))/15)
        out['operators'][op]={'models':models,'observed':(full[1:]/30).tolist(),'clean_rate':full[0]/150,'group_observed':[(a[g].sum(0)[1:]/15).tolist() for g in groups],'group_rates':[float(a[g,1:].sum()/75) for g in groups],'group_rate_ci':np.quantile(rates,[.025,.975],axis=0).T.tolist(),'contrast_ci':quant(contrasts),'loso_logloss':{k:float(np.mean(v)) for k,v in cv.items()},'loso_by_scene':cv}
        print(op,'done',flush=True)
    return out

def clean_json(x):
    if isinstance(x,dict):return {k:clean_json(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean_json(v) for v in x]
    if isinstance(x,(float,np.floating)) and not np.isfinite(x):return '>1' if x==math.inf else None
    if isinstance(x,np.generic):return x.item()
    return x

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cells',type=Path,default=ROOT/'data/cells.json');p.add_argument('--key',type=Path);p.add_argument('--judgments',type=Path);p.add_argument('--bootstrap',type=int,default=1000);p.add_argument('--seed',type=int,default=3404);p.add_argument('--output',type=Path,default=ROOT/'results.json');args=p.parse_args()
    if bool(args.key)!=bool(args.judgments):p.error('supply both raw files')
    if args.bootstrap<1:p.error('bootstrap must be positive')
    d=from_raw(args.key,args.judgments) if args.key else load(args.cells)
    args.output.write_text(json.dumps(clean_json(run(d,args.bootstrap,args.seed)),indent=2,allow_nan=False))
