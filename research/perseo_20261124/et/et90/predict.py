"""ET90–92. Two stages, one common tail probability, no threshold search."""
from pathlib import Path
import numpy as np,pandas as pd,sys,gzip
from sklearn.linear_model import LogisticRegression
from types import SimpleNamespace as NS
from copy import copy
H=Path(__file__).resolve().parent
P=H.parent; O=H/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et87'))
import risk
from risk import z,M,quarter
K=['market','date'];ID=K+['ticker']
FIELDS=['logvol','mom21','mom63','high','breadth','balance']
MODELS={'amplitude':[0],'vol':[0],'base':[0,1,2],'extended':list(range(6)),
        'only_high':[0,1,2,3],'only_breadth':[0,1,2,4],'only_balance':[0,1,2,5]}
METHODS=['even','past']+list(MODELS)[1:]
def write(x,n):
    pd.DataFrame(x).to_csv(O/(n+'.csv'),index=False,float_format='%.17g')
def read(n):
    return pd.read_csv(O/(n+'.csv'),float_precision='round_trip')
def previous(k):
    return pd.read_csv(P/(k+'.csv'),float_precision='round_trip')
def pack(x,key):
    b=gzip.compress(x.to_csv(index=False,float_format='%.17g').encode(),mtime=0,compresslevel=6)
    if len(b)>390000:
        h=len(x)//2;pack(x.iloc[:h],key+'_a');pack(x.iloc[h:],key+'_b')
    else:(O/(key+'.csv.gz')).write_bytes(b)
def unpack(key):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(key+'*.csv.gz'))],ignore_index=True)
def features(t,raw,days,names):
    ids=names.get_indexer(t.names);assert ids.min()>=0
    k=days.get_loc(t.dt)
    h=raw['close'][max(0,k-252):k,ids].astype(float)
    assert days[k-1]<pd.Timestamp(t.dt)
    np.testing.assert_equal(t.window,h[-64:])
    ok=(h>0)&np.isfinite(h)
    high=np.full(len(ids),np.nan)
    valid=(ok.sum(0)>=200)&ok[-5:].any(0)
    if valid.any():
        j=np.flatnonzero(valid)
        latest=len(h)-1-ok[::-1,j].argmax(0)
        high[j]=np.log(h[latest,j]/np.where(ok[:,j],h[:,j],-np.inf).max(0))
    y=np.diff(np.log(np.where(ok[-64:],h[-64:],np.nan)),axis=0)
    cut=np.isfinite(y[:,:t.n]).sum(1)>=10
    med=np.full(63,np.nan);med[cut]=np.nanmedian(y[cut,:t.n],axis=1)
    r=y-med[:,None];cnt=np.isfinite(r).sum(0)
    sign=np.nansum(np.sign(r),axis=0)/np.maximum(cnt,1)
    sq=np.nansum(r**2,axis=0)
    bal=np.divide(np.nansum(r*abs(r),axis=0),sq,out=np.zeros(len(ids)),where=sq>0)
    assert np.max(abs(bal))<1.0000001 and (cnt==t.obs).all()
    return np.column_stack([t.fx[:,0],t.fx[:,2:4],high,sign,bal]),ok.sum(0)
def build():
    db=risk.panel()
    for m in M:
        raw=z.carica(m);days=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
        for t in (a for a in db.values() if a.m==m):
            t.X,t.longobs=features(t,raw,days,names)
            t.returns=t.y-np.median(t.y[t.V]) if t.fit else np.full(t.n,np.nan)
    return db
def logit(x,y,w):
    mu=w@x;sd=np.sqrt(w@((x-mu)**2));sd[sd<1e-12]=1.
    v=np.clip((x-mu)/sd,-5,5)
    if y.min()==y.max():return NS(freq=float(w@y),mu=mu,sd=sd,b=None)
    model=LogisticRegression(C=10.,fit_intercept=True,solver='lbfgs',tol=1e-11,max_iter=600)
    model.fit(v,y,sample_weight=w)
    assert model.n_iter_[0]<600
    return NS(freq=float(w@y),mu=mu,sd=sd,b=np.r_[model.intercept_,model.coef_[0]])
def train(times,q):
    blocks={False:[],True:[]}
    for t in times:
        if not isinstance(t.end,str) or t.end>=q or not t.fit:continue
        assert t.dt<t.end<q
        ok=t.V&t.ok[:t.n]
        extreme=abs(t.returns)>=.05
        for direction in [False,True]:
            # Same complete training cases for all directional models.
            sel=ok&extreme&np.isfinite(t.X[:t.n]).all(1) if direction else ok
            if sel.any():
                y=t.returns[sel]>=.05 if direction else extreme[sel]
                blocks[direction].append((t.X[:t.n][sel],y,np.full(sel.sum(),1/float(sel.sum())),t.end))
    models={};coef=[]
    for direction,rows in blocks.items():
        assert len(rows)>=12
        x,y,w=[np.concatenate(col) for col in list(zip(*rows))[:3]];w/=len(rows)
        last=max(i[-1] for i in rows)
        for key,cols in MODELS.items():
            if (key=='amplitude')==direction:continue
            f=logit(x[:,cols],y,w);models[key]=f
            rec=dict(market=times[0].m,cut=q,model=key,last=last,n_dates=len(rows),n_rows=len(x),freq=f.freq,
                     intercept=f.b[0] if f.b is not None else np.nan)
            for j,k in enumerate(cols):
                name=FIELDS[k];rec['mean_'+name]=f.mu[j];rec['sd_'+name]=f.sd[j]
                rec[name]=f.b[j+1] if f.b is not None else 0
            coef.append(rec)
    return models,coef
def emit(t,models):
    ok=t.ok;out={}
    for key,cols in MODELS.items():
        f=models[key];v=np.clip((t.X[:,cols]-f.mu)/f.sd,-5,5)
        score=1/(1+np.exp(-f.b[0]-v@f.b[1:])) if f.b is not None else np.full(len(v),f.freq)
        score[~ok]=np.nan
        if key in ['extended','only_high','only_breadth','only_balance']:
            score=np.where(np.isfinite(t.X[:,3]),score,out['base'])
        out[key]=score
    out['even']=np.where(ok,.5,np.nan)
    out['past']=np.where(ok,models['base'].freq,np.nan)
    for model in METHODS:
        out['p_up_'+model]=out['amplitude']*out[model]
        out['p_down_'+model]=out['amplitude']*(1-out[model])
    cut=np.quantile(t.X[:t.n,0][ok[:t.n]],[.2,.4,.6,.8])
    out['quintile']=np.where(ok,1+np.searchsorted(cut,t.X[:,0]),0)
    return pd.DataFrame(out)
def main():
    db=build();pred=[];top=[];coeff=[];clock=[]
    for m in M:
        hist=[t for t in db.values() if t.m==m]
        for q in sorted({quarter(t.dt) for t in hist if t.dt>='2022'}):
            mod,est=train(hist,q);coeff+=est
            prefix=[t for t in hist if isinstance(t.end,str) and t.end<q]
            mod2,rec=train(prefix,q)
            pd.testing.assert_frame_equal(pd.DataFrame(est),pd.DataFrame(rec))
            for t in hist:
                if quarter(t.dt)!=q:continue
                s=emit(t,mod)
                poison=copy(t);poison.y=np.full(t.n,999.);poison.held=-np.ones(2);poison.returns=np.full(t.n,888.)
                poison.fit=False;poison.label=None
                pd.testing.assert_frame_equal(s,emit(poison,mod2))
                s.insert(0,'ticker',t.names);s.insert(0,'date',t.dt);s.insert(0,'market',m)
                s['month']=t.mo;s['ok']=t.ok;s['obs252']=t.longobs;s['fallback_high']=~np.isfinite(t.X[:,3])
                s[FIELDS]=t.X;s['position']=np.where(np.arange(len(s))<t.n,np.arange(1,len(s)+1),0)
                people=s.iloc[t.slots].copy();people['slot']=[0,1];pred.append(people)
                top.append(s.iloc[:10])
                clock.append(dict(market=m,date=t.dt,last_price=t.xday,latest_plan=t.g.plan_known.max(),cut=q,
                    latest_train=max(x['last'] for x in est),n=t.n,ok=t.ok[:t.n].sum(),fallback=t.arch,
                    used_high=(np.isfinite(t.X[:t.n,3])&t.ok[:t.n]).sum(),max_change=0))
    people=pd.concat(pred,ignore_index=True)
    ref=previous('et87/out/signals')[ID+['slot','full_chosen','vol_chosen','full','log_vol']]
    p=people.merge(ref,on=ID+['slot'],validate='1:1')
    assert len(p)==348 and np.allclose(p.logvol,p.log_vol,atol=1.e-12) and p.ok.all()
    p=p.merge(previous('et87/out/weights'),on=ID+['slot'],validate='1:1')
    for k in ['extended','base','vol']:
        p[k+'_chosen']=p.full_chosen&p[k].lt(.5)&~p.fallback_high
    p['saved']=p.full_chosen&~p.extended_chosen
    assert (p.groupby(K).extended_chosen.sum()<=1).all()
    p['no_ung_chosen']=p.extended_chosen&p.ticker.ne('UNG')
    ten=pd.concat(top,ignore_index=True)
    # Freeze all ET83 choices before checking their outcomes. Read ex ante columns only.
    old=pd.read_csv(P/'et83/out/events.csv',usecols=K+['month','old','challenger','gate','weight','cost'],float_precision='round_trip')
    el=old[old.gate].copy()
    a=el.merge(p[ID+['p_up_extended']].rename(columns={'ticker':'old','p_up_extended':'old_p'}),on=K+['old'],validate='1:1')
    a=a.merge(ten[ID+['p_up_extended']].rename(columns={'ticker':'challenger','p_up_extended':'new_p'}),on=K+['challenger'],validate='1:1')
    assert len(a)==len(el)
    a['cancel']=a.old_p>a.new_p
    write(a,'swaps');write(p,'predictions');write(coeff,'fits');write(clock,'clock');pack(ten,'top10')
    print(p.groupby('market')[['ok','fallback_high','full_chosen','extended_chosen','base_chosen','saved']].sum().to_string())
    print(a.groupby('market').cancel.agg(['sum','size']))
if __name__=='__main__':main()
