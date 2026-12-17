"""ET93. No scoring here. Two-stage local models with equal month weights."""
from pathlib import Path
import numpy as np, pandas as pd, sys, gzip, json
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'et87'))
import risk as r
O=H/'out';O.mkdir(exist_ok=True)
K=['market','date'];ID=K+['ticker'];M=r.M
modes=['coin','freq','V','M','P']
def put(a,name):
    pd.DataFrame(a).to_csv(O/(name+'.csv'),float_format='%.17g',index=False)
def get(name):return pd.read_csv(O/(name+'.csv'),float_precision='round_trip')
def pack(a,name):
    data=gzip.compress(a.to_csv(index=False,float_format='%.17g').encode(),mtime=0)
    if len(data)>390000:
        h=len(a)//2
        pack(a.iloc[:h],name+'_a');pack(a.iloc[h:],name+'_b')
    else:(O/(name+'.csv.gz')).write_bytes(data)
def unpack(name):return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(name+'*.csv.gz'))],ignore_index=True)
def panel():
    db=r.panel()
    for t in db.values():
        u=t.window
        a=np.diff(np.log(np.where(np.isfinite(u)&(u>0),u,np.nan)),axis=0)
        ref=a[:,:t.n]
        enough=np.isfinite(ref).sum(axis=1)>=10
        b=np.full(63,np.nan);b[enough]=np.nanmedian(ref[enough],axis=1)
        z=a-b[:,None]
        y=np.where(np.isfinite(z),z,0)
        s2=(y*y).sum(axis=0)
        idx=np.argmax(np.abs(y),axis=0)
        jump=y[idx,np.arange(y.shape[1])]/np.sqrt(np.where(s2>0,s2,1.))
        delta=(y*np.abs(y)).sum(axis=0)/np.where(s2>0,s2,1.)
        tilt=np.sign(y).sum(axis=0)/np.maximum(1,t.obs)
        ok=t.ok & (s2>0)
        np.testing.assert_allclose(delta[ok],1-2*t.fx[ok,4],atol=1.e-12)
        t.x=np.c_[t.fx[:,:4],tilt,delta,jump];t.x[~t.ok]=np.nan
        assert np.isfinite(t.x[t.ok]).all()
    return db
def design(x,k):
    if k=='A':return np.c_[x[:,:2],np.abs(x[:,2:4])]
    return x[:,:{'V':2,'M':4,'P':7}[k]]
def fit(ts,q):
    blocks=[]
    for t in ts:
        if not (isinstance(t.end,str) and t.end<q and t.fit):continue
        use=t.V & t.ok[:t.n]
        if not use.any():continue
        y=t.y[use]-np.median(t.y[t.V])
        blocks.append((t.end,t.x[:t.n][use],y))
    assert len(blocks)>=12 and max(a[0] for a in blocks)<q
    params={}
    for k in ['A','V','M','P']:
        pieces=[]
        for dt,x,y in blocks:
            mask=np.ones(len(y),bool) if k=='A' else abs(y)>=.05
            if mask.any():pieces.append((design(x[mask],k),y[mask],np.ones(mask.sum())/mask.sum(),dt))
        assert len(pieces)>=12
        x,y,w=[np.concatenate(g) for g in list(zip(*pieces))[:3]]
        w/=len(pieces)
        label=(np.abs(y)>=.05 if k=='A' else y>0).astype(int)
        mu=w@x;sd=np.sqrt(w@((x-mu)**2));sd[sd<1e-12]=1.
        parm=dict(n=len(y),dates=len(pieces),last=max(p[-1] for p in pieces),mean=mu.tolist(),sd=sd.tolist(),freq=float(w@label),beta=None)
        if k=='A':
            groups=[y<=-.05,abs(y)<.05,y>=.05]
            parm['values']=[float(np.average(y[i],weights=w[i])) if i.any() else 0. for i in groups]
        if label.min()!=label.max():
            model=LogisticRegression(C=10.,solver='lbfgs',max_iter=600,tol=1e-11)
            model.fit(np.clip((x-mu)/sd,-5,5),label,sample_weight=w)
            assert model.n_iter_[0]<600
            parm['beta']=np.r_[model.intercept_,model.coef_[0]].tolist()
        params[k]=parm
    return params
def predict(x,params):
    p={}
    for k,b in params.items():
        z=np.clip((design(x,k)-b['mean'])/b['sd'],-5,5)
        coef=b['beta']
        p[k]=expit(coef[0]+z@np.array(coef[1:])) if coef is not None else np.repeat(b['freq'],len(x))
    p['coin']=np.repeat(.5,len(x));p['freq']=np.repeat(params['P']['freq'],len(x))
    val=params['A']['values'];a=p['A']
    for k in modes:
        p[k+'_up']=a*p[k];p[k+'_down']=a*(1-p[k])
        p[k+'_score']=a*(2*p[k]-1)
        p[k+'_est']=p[k+'_up']*val[2]+p[k+'_down']*val[0]+(1-a)*val[1]
    return p
def main():
    db=panel();models={};anchors=r.read('weights').set_index(ID)
    lines=[];plans=[];clock=[]
    for m in M:
        ts=[t for t in db.values() if t.m==m]
        for q in sorted({r.quarter(t.dt) for t in ts if t.dt>='2022'}):
            mod=fit(ts,q)
            prefix=[t for t in ts if isinstance(t.end,str) and t.end<q]
            assert fit(prefix,q)==mod
            models[m+'_'+q]=mod
            for t in ts:
                if r.quarter(t.dt)!=q:continue
                idx=list(dict.fromkeys(list(t.slots)+list(range(10))))
                g=pd.DataFrame(dict(market=m,date=t.dt,month=t.mo,ticker=t.names[idx],ok=t.ok[idx],
                         position=[j+1 if j<t.n else 0 for j in idx],slot=[list(t.slots).index(j) if j in t.slots else -1 for j in idx]))
                out=predict(t.x[idx],mod)
                for k,values in out.items():g[k]=np.where(g.ok,values,np.nan)
                for j,k in enumerate(['log_vol','vol_ratio','mom21','mom63','balance','asymmetry','jump']):g[k]=t.x[idx,j]
                assert t.xday<t.dt and t.prev<t.dt and max(b['last'] for b in mod.values())<q
                h=g.iloc[:2]
                weights=[anchors.loc[(m,t.dt,k),'target'] for k in h.ticker]
                w=np.array(weights);lo=w.argmin();hi=1-lo
                active=bool(min(w)>0 and abs(w[0]-w[1])>1e-12)
                row=dict(market=m,date=t.dt,month=t.mo,ticker0=h.ticker.iat[0],ticker1=h.ticker.iat[1],w0=w[0],w1=w[1],
                        lower=lo if active else -1,equal=active,native=t.native)
                for k in ['M','P']:
                    row[k]=bool(active and h.ok.all() and h[k+'_up'].iat[lo]>h[k+'_up'].iat[hi] and h[k+'_est'].iat[lo]>h[k+'_est'].iat[hi])
                plans.append(row);lines.append(g)
                clock.append(dict(market=m,date=t.dt,last_price=t.xday,plan_known=t.prev,quarter=q,
                    max_end=max(b['last'] for b in mod.values()),available=int(h.ok.sum()),archive=t.arch))
    assert len(models)==60 and len(plans)==174
    f=pd.concat(lines,ignore_index=True);hf=f[f.slot>=0]
    assert len(hf)==348 and not f.duplicated(ID).any()
    old=r.read('signals').merge(hf,on=ID,validate='1:1');assert len(old)==348
    for k in ['log_vol','vol_ratio','mom21','mom63']:np.testing.assert_allclose(old[k+'_x'],old[k+'_y'])
    put(plans,'plans');put(clock,'clock');pack(f,'forecasts')
    (O/'parameters.json').write_text(json.dumps(models,sort_keys=True,allow_nan=False,indent=1)+'\n')
    print(pd.DataFrame(plans).groupby('market')[['equal','M','P']].sum())
if __name__=='__main__':main()
