"""Previsioni basate solo sulle origini mature. Nessun calcolo dei guadagni di portafoglio."""
import sys
from base178 import *
sys.path.insert(0,'et177')
import common as src
XCOL=src.FULL+[p+'_'+s for s in 'ab' for p in ['w','w5','w20']]+['share','stops','past5','from_high']
YCOL=['v1','v2','v3','v4']
KEYS=K+['cut','known','used','nav_date','a','b','age','w_a','available','B']
def extend(a,nav):
    a=a.copy();a['w_b']=1-a.w_a
    for s in 'ab':
        for n in ('5','20'):a['w'+n+'_'+s]=a['w_'+s]*a['z'+n+'_'+s]
    x=[]
    for r in a.itertuples():
        i=nav.index.searchsorted(r.known,side='right')-1
        if i<0:x.append([0,0,0,0]);continue
        assert nav.index[i]==r.nav_date and r.used<=r.known<r.date
        x.append([nav.exposure_after.iloc[i],nav.stops.iloc[max(0,i-4):i+1].sum(),
             nav.nav.iloc[i]/nav.nav.iloc[max(0,i-5)]-1,nav.nav.iloc[i]/nav.nav.iloc[max(0,i-19):i+1].max()-1])
    a[XCOL[-4:]]=x
    assert np.isfinite(a[a.available][XCOL].to_numpy(float)).all()
    return a
def design(a):
    mirror=[k[:-1]+('b' if k[-1]=='a' else 'a') if k.endswith(('_a','_b')) else k for k in XCOL]
    return np.vstack([a[XCOL].to_numpy(float),a[mirror].to_numpy(float)])
def fit(a,g):
    mo=a.date.str[:7]
    w=1/(mo.groupby(mo).transform('size').to_numpy()*mo.nunique())
    w=np.tile(w/2,2)
    assert abs(w.sum()-1)<1.e-12
    raw=design(a);mu=w@raw;sd=np.sqrt(w@((raw-mu)**2));sd[sd<1.e-10]=1.
    X=np.column_stack([np.ones(len(w)),(raw-mu)/sd])
    y=a[YCOL].to_numpy();Y=np.vstack([y,y[:,[1,0,2,3]]])
    coef=np.linalg.solve(X.T@(w[:,None]*X)+np.diag([0]+[.25]*len(XCOL)),X.T@(w[:,None]*Y))
    ix=g.available;n=ix.sum()
    pred=np.full((len(g),4),np.nan)
    f=np.column_stack([np.ones(n*2),(design(g[ix])-mu)/sd])@coef
    assert np.allclose(f[:n],f[n:,[1,0,2,3]],atol=1.e-10,rtol=0.)
    pred[ix]=(f[:n]+f[n:,[1,0,2,3]])/2
    return pred,w@Y,np.column_stack([np.r_[0,mu],np.r_[1,sd],coef])
def decide(values,cols):
    v=np.column_stack([np.zeros(len(values)),values]);good=np.isfinite(values).all(1)
    v[~good]=0;v[:,[j for j in range(5) if j not in cols]]=-np.inf
    return np.argmax(v>=v.max(1,keepdims=True)-1.e-12,axis=1)
def predict(m,features,nav,labels,prior):
    a=extend(features,nav);rows=[];history=[];beta=[]
    for q,g in a.loc[a.date>=START].groupby('cut'):
        train=a[(a.date<q)&a.available].merge(labels[labels.mature&(labels.end<q)],on=K,validate='1:1')
        assert len(train)>60 and train.end.max()<q and (train.date<train.end).all()
        mo=train.date.str[:7];u=sorted(mo.unique());split=u[len(u)//2]
        history.append(dict(m=m,cut=q,last=train.end.max(),windows=len(train),plans=train.plan.nunique(),
                    months=len(u),second_start=split,first=(mo<split).sum(),second=(mo>=split).sum()))
        x=g[KEYS].merge(prior,on=K,validate='1:1');assert len(x)==len(g)
        x['last_training']=train.end.max()
        for prefix,part in [('p',train),('b',train[mo<split]),('c',train[mo>=split])]:
            pr,mean,co=fit(part,g)
            x[[prefix+str(k) for k in range(1,5)]]=pr
            if prefix=='p':
                p=pr;x[['f1','f2','f3','f4']]=np.tile(mean,(len(g),1))
            for col,vec in zip(['constant']+XCOL,co):
                beta.append([m,q,prefix,col,*vec])
        wa=x.w_a.to_numpy();wb=1-wa
        ta=-.5*wa*(x.pred_a.to_numpy()+g.cost_a.to_numpy())
        tb=-.5*wb*(x.pred_b.to_numpy()+g.cost_b.to_numpy())
        tx=-(wa*x.pred_a.to_numpy()+wb*x.pred_b.to_numpy()+.003+wa*(g.cost_a.to_numpy()-.003))
        t=np.column_stack([ta,tb,ta+tb,tx])
        assert np.array_equal(np.isfinite(t).all(1),x.available)
        x[['t1','t2','t3','t4']]=t
        for arm,cols in zip(['V','N','S','H','X'],[[0,1,2,3,4],[0,1,2,3],[0,1,2],[0,3],[0,4]]):
            x['signal_'+arm]=decide(p,cols)
        x['signal_T']=decide(t,range(5))
        v=x.signal_V.to_numpy()
        def positive(pfx):
            v0=np.column_stack([np.zeros(len(g)),x[[pfx+str(k) for k in range(1,5)]]])
            return v0[np.arange(len(g)),v]>0
        x['signal_C']=np.where(positive('b')&positive('c'),v,0)
        rows.append(x.drop(columns=['pred_a','pred_b']))
    r=pd.concat(rows,ignore_index=True);assert r.date.is_monotonic_increasing
    for arm in POL:
        sig=r['signal_'+arm];assert (sig[~r.available]==0).all()
        r[arm]=sig.where(sig.ne(0).groupby(r.plan).cumsum()==1,0)
        assert not r[r[arm]!=0].plan.duplicated().any()
    return r,history,beta
def main():
    features=rd('et177/features.csv.gz')
    labels=join('branches')[K+['mature','end']+YCOL]
    prior=rd('et177/predictions.csv',usecols=K+['pred_a','pred_b']).merge(
                   rd('et177/decisions.csv',usecols=K+['J']),on=K,validate='1:1')
    ref=rd('q172/prova/out/e_nav.csv.gz',usecols='market arm scenario date nav exposure_after stops'.split())
    out=[];counts=[];coef=[];qc=[]
    for m in M:
        nav=ref.query("market==@m & arm=='UNICA' & scenario=='base'").set_index('date')
        f=features[features.m==m].reset_index(drop=True);d=src.source(m)
        b=labels[labels.m==m];p=prior[prior.m==m]
        result,h,k=predict(m,f,nav,b,p)
        counts+=h;coef+=k;out.append(result)
        for last in ['2024-06-14','2025-06-30']+[result[result.date.str.startswith(y)].date.min() for y in ['2024','2025','2026']]:
            for poison in [False,True]:
                raw=src.build(src.prefix(d,last,poison));raw['nav_date']=raw.nav_date.replace('',np.nan)
                pd.testing.assert_frame_equal(raw,f[f.date<=last],check_dtype=False,atol=1.e-10,rtol=0.)
                nv=nav.loc[:last].copy();bb=b[b.end<=last].copy();pp=p[p.date<=last].copy()
                if poison:
                    nv=nav.copy();nv.loc[nv.index>last]=1.e8
                    bb=b.copy();bb.loc[bb.end>last,YCOL]=-1.e8
                    pp=p.copy();pp.loc[pp.date>last,['pred_a','pred_b']]=1.e8
                test=predict(m,raw,nv,bb,pp)[0]
                pd.testing.assert_frame_equal(test,result[result.date<=last],check_dtype=False,atol=1.e-10,rtol=0.)
                qc.append(dict(m=m,through=last,poison=poison,features=len(raw),forecasts=len(test)))
        print('congelamento',m,len(result),len(h),flush=True)
    y=pd.concat(out,ignore_index=True)
    assert len(y)==479 and y.available.sum()==465 and y.B.sum()==98 and len(counts)==36
    save(y,'predictions.csv');save(y[KEYS+['last_training','J']+POL],'decisions.csv')
    save(counts,'training.csv');save(qc,'prefix.csv')
    save(pd.DataFrame(coef,columns='m cut model variable mean scale b1 b2 b3 b4'.split()),'coefficients.csv.gz')
if __name__=='__main__':main()
