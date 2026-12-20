"""ET176 A e B. Fissare entrambe le regole prima della valutazione."""
import sys
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,'q172/prova')
from rettifiche import carica
D=Path('et176')
M=['USA','EU','TR'];K=['market','date','ticker']
def rd(p,**kwargs):return pd.read_csv(p,float_precision='round_trip',**kwargs)
def save(t,name):
    extra=dict(compression={'method':'gzip','mtime':0}) if name.endswith('.gz') else {}
    pd.DataFrame(t).to_csv(D/name,index=False,**extra)
def loadfiles(prefix,cols):
    return pd.concat([rd(p,usecols=cols) for p in sorted(Path('et119/out').glob(prefix+'_*.gz'))],ignore_index=True)

COLS=['z5','z20','z50','lv','lr','acc','tail','sign','size','signed_size']
NAMES=COLS+['rho_'+x for x in COLS]
def matrix(g,d):
    rank=g.loc[g.rep].sort_values(['position','ticker']).index[:20]
    a=g.loc[g.index.isin(rank)|g.f7].copy()
    a=a[a.avail].set_index('ticker')
    ids=pd.Index(d['names']).get_indexer(a.index)
    day=pd.DatetimeIndex(d['dates'])
    j=day.searchsorted(a.known.iloc[0],side='right')-1
    assert (ids>=0).all() and (a.used==str(day[j].date())).all() and (a.used<=a.known).all() and (a.known<a.date).all()
    r=np.diff(np.log(d['close'][j-50:j+1,ids]),axis=0)
    sig=np.exp(a.lv)
    assert np.allclose(sig,r[:40].std(0,ddof=1))
    a['acc']=(r[-5:].mean(0)-r[-20:-5].mean(0))/sig
    a['tail']=a.p+a.down
    a['size']=a['tail']*np.sqrt(21)*sig
    a['signed_size']=a['size']*(2*a.sign-1)
    X=a[COLS].to_numpy()
    assert np.isfinite(X).all() and a['tail'].between(0,1.000001).all() and a.sign.between(0,1).all()
    w=r[-40:]-r[-40:].mean(0)
    norms=np.linalg.norm(w,axis=0)
    z=np.divide(w,norms,out=np.zeros_like(w),where=norms>0)
    C=(z.T@z).clip(-1,1)
    return a,X,C
def contrasts(x,rho,i,j):
    diff=x[j]-x[i]
    return np.concatenate([diff,diff*rho[i,j,None]],axis=-1)
def train_month(a,x,rho,d,targets,q):
    # Read the opening outcomes only after the whole period has matured.
    dt=a.date.iloc[0]
    h=targets.loc[a.index]
    assert h.complete.all() and h.end.nunique()==1 and dt<h.end.iloc[0]<q
    l,k=pd.DatetimeIndex(d['dates']).get_indexer([dt,h.end.iloc[0]])
    ids=pd.Index(d['names']).get_indexer(a.index)
    op=d['open'][[l,k]][:,ids];vol=d['volume'][[l,k]][:,ids]
    valid=((op>0)&np.isfinite(op)&(vol>0)&np.isfinite(vol)).all(0)
    assert 0<=l<k and np.array_equal(valid,h.valid)
    i,j=np.triu_indices(len(a),k=1)
    f=a.family_id.to_numpy()
    ok=valid[i]&valid[j]&(f[i]!=f[j])
    i=i[ok];j=j[ok];n=len(i)
    if n==0:return None  # nessuna coppia ammissibile, nessun esempio di apprendimento
    Z=contrasts(x,rho,i,j)
    y=op[1,j]/op[0,j]-op[1,i]/op[0,i]
    assert np.array_equal(Z,-contrasts(x,rho,j,i))
    return Z.T@Z/n,Z.T@y/n,n,h.end.iloc[0]
def coefficients(past):
    gram=np.mean([v[0] for v in past],axis=0)
    xy=np.mean([v[1] for v in past],axis=0)
    scale=np.sqrt(gram.diagonal());assert scale.min()>0
    beta=np.linalg.solve(gram/np.outer(scale,scale)+.25*np.eye(len(scale)),xy/scale)
    return beta/scale,scale
def forecast(m,g,d,plans,targets,ref):
    pending={};past=[];out=[];history=[];weights=[]
    for q,tr in g.groupby('cut'):
        if q>='2024-01-01':
            for dt in list(pending):
                h=targets.loc[dt]
                if not h.complete.all() or not (h.end.iloc[0]<q):continue
                row=train_month(*pending.pop(dt),d,h,q)
                if row is not None:past.append(row)
                else:print(m,dt,"nessuna coppia ammissibile",flush=True)
            coef,rms=coefficients(past)
            last=max(v[3] for v in past)
            assert last<q and len(past)>=12
            history.append(dict(m=m,cut=q,last=last,months=len(past),pairs=sum(v[2] for v in past)))
            weights.extend(dict(m=m,cut=q,name=n,coef=b,rms=r) for n,b,r in zip(NAMES,coef,rms))
        for dt,t in tr.groupby('date'):
            a,X,C=matrix(t,d);pending[dt]=(a,X,C)
            if dt<'2024-01-01':continue
            p=plans.loc[dt];assert p.known<dt and p.known==a.known.iloc[0]
            prev=ref.loc[:p.known].iloc[-1];unit=.1*prev.nav
            cost=.006+4/unit
            i,j=a.index.get_indexer([p.fav,p.mate])
            pred=rho=np.nan;act=0
            if min(i,j)>=0:
                assert a.f7.iloc[[i,j]].all()
                rho=C[i,j];pred=float(contrasts(X,C,i,j)@coef)
                assert abs(pred+contrasts(X,C,j,i)@coef)<1.e-12
                act=int(pred>cost)-int(pred<-cost)
            out.append(dict(m=m,date=dt,known=p.known,used=p.used,cut=q,trained_through=last,nav_date=prev.name,
                    a=p.a,b=p.b,fav=p.fav,mate=p.mate,w_fav=p.w_fav,rho=rho,pred=pred,hurdle=cost,
                    to_mate=.1*(pred-cost),to_fav=.1*(-pred-cost),A=act,weight_fav_A=p.w_fav-.1*act))
    return out,history,weights
def windows(m,d,s,ref,first):
    day=pd.DatetimeIndex(d['dates']);names=pd.Index(d['names'])
    dates=ref.index.to_numpy()
    origins=s.index[(s.index>=first)&(s.index<dates[-1])]
    assert list(origins)==ref.index[(ref.event==1)&(ref.index>=first)&(ref.index<dates[-1])].tolist()
    out=[]
    for plan,nxt in zip(origins,list(origins[1:])+[dates[-1]]):
        p=s.loc[plan];ids=names.get_indexer([p.a,p.b]);assert ids.min()>=0 and p.a!=p.b
        l=ref.index.get_loc(plan);k=ref.index.get_loc(nxt)
        for t in range(l,k,5):
            u=min(k,t+5)
            known=p.known if l==t else dates[t-1]
            j=day.searchsorted(known,side='right')-1
            assert j>=20 and str(day[j].date())<=known<dates[t]
            c=d['close'][j-20:j+1,ids];v=d['volume'][j-20:j+1,ids]
            valid=((c>0)&np.isfinite(c)).all(0)&np.isfinite(v[-1])&(v[-1]>0)&(((v>0)&np.isfinite(v)).sum(0)>=18)
            r=np.diff(np.log(np.where(c>0,c,np.nan)),axis=0)
            r[:,~valid]=np.nan
            fast=r[-5:].mean(0);slow=r[:-5].mean(0)
            weak=valid&(fast<0)&(fast<slow)
            out.append(dict(m=m,plan=plan,date=dates[t],end=dates[u],days=u-t,known=known,used=str(day[j].date()),
                   a=p.a,b=p.b,available=valid.all(),fast_a=fast[0],slow_a=slow[0],fast_b=fast[1],slow_b=slow[1],
                   weak_a=weak[0],weak_b=weak[1],B=int(weak.all())))
    assert all(r['end']==s['date'] for r,s in zip(out,out[1:]))
    return out
def run():
    x=rd('et175/features.csv.gz').merge(loadfiles('forecast',K+['p','down','sign']),on=K,how='left',validate='1:1')
    y=loadfiles('outcome',K+['end','complete','valid'])
    p=rd('et175/plans.csv',usecols='m date known used a b fav mate w_fav'.split())
    signals=rd('q172/inputs/Perseo_F29/results/signals.csv',usecols=['market','date','known','a','b'])
    ref=rd('q172/prova/out/e_nav.csv.gz',usecols=['market','date','arm','scenario','event','nav']).query("arm=='UNICA' & scenario=='base'")
    P=[];H=[];F=[];W=[]
    for m in M:
        d=carica(m);nav=ref[ref.market==m].set_index('date')
        plans=p[p.m==m].set_index('date')
        assert len(plans)==34 and nav.index.is_monotonic_increasing and nav.index.is_unique
        a,b,c=forecast(m,x[x.market==m],d,plans,y[y.market==m].set_index(['date','ticker']).sort_index(),nav)
        w=windows(m,d,signals[signals.market==m].set_index('date'),nav,plans.index.min())
        assert len(a)==34 and len(b)==12
        P+=a;H+=b;F+=c;W+=w
        print(m,len(a),sum(r['A']!=0 for r in a),len(w),sum(r['B'] for r in w),flush=True)
    save(P,'plans.csv');save(W,'windows.csv');save(H,'training.csv');save(F,'coefficients.csv')
if __name__=='__main__':run()
