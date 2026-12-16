"""ET84–86. Run in et/ after restoring Q with et79/core79.py."""
from pathlib import Path
import sys,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'et79'))
import core79 as z
import pandas as pd,numpy as np
from types import SimpleNamespace
M=z.M
O=HERE/'out'
O.mkdir(exist_ok=True)
def write(t,key):
    pd.DataFrame(t).to_csv(O/(key+'.csv'),index=False,float_format='%.17g')
def read(key):return pd.read_csv(O/(key+'.csv'),float_precision='round_trip')
def cut(d):return str(pd.Period(d,freq='Q').start_time.date())
def centered(x):return x-x.mean(0)
def check():
    for line in (z.H/'outputs.sha256').read_text().splitlines():
        h,f=line.split()
        if Path(f).name in ['actions.csv.gz','fit.csv','coverage.csv','accounts.csv']:
            assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
def peers(h):
    # Correlation uses the earlier 42 returns. Signal uses the later 21.
    assert h.shape[0]==64
    n=h.shape[1]; ix=np.full((n,5),-1,dtype=int); features=np.zeros((n,2))
    good=np.flatnonzero((np.isfinite(h)&(h>0)).all(axis=0))
    r=np.diff(np.log(h[:,good]),axis=0)
    a=centered(r[:42]); norm=np.linalg.norm(a,axis=0)
    positive=norm>1.e-12
    good=good[positive]
    a=a[:,positive]/norm[positive];mom=r[42:,positive].sum(0)
    if len(good)<4:return ix,features
    rho=a.T@a; np.fill_diagonal(rho,-2)
    for k,i in enumerate(good):
        pool=np.flatnonzero(rho[k]>=.60)
        if len(pool)<3:continue
        pos=pool[np.argsort(-rho[k,pool],kind='stable')[:5]]
        ix[i,:len(pos)]=good[pos]
        features[i,0]=mom[pos].mean()
        features[i,1]=mom[k]-features[i,0]
    ok=ix[:,0]>=0
    if ok.any():features[ok]=(pd.DataFrame(features[ok]).rank(method='average').values-(ok.sum()+1)/2)/ok.sum()
    return ix,features
def setup():
    check()
    db,meta=z.panel()
    pd.testing.assert_frame_equal(meta.fillna(''),z.read('coverage').fillna(''),check_dtype=False)
    for v in db.values():
        assert v.prev<v.dt and (v.g.input_utc_proxy<v.g.decision_utc_proxy).all()
        assert v.g.family.is_unique
        v.ixp,f=peers(v.h);v.X=np.c_[v.x,f]
        assert np.isfinite(v.X).all()
    return db
def reg(db,q):
    blocks=[];recent={};latest={};sizes={}
    for m in M:
        hist=[v for v in db.values() if v.m==m and isinstance(v.end,str) and v.end<q and v.fit]
        assert len(hist)>=12
        sizes[m]=len(hist);latest[m]=max(t.end for t in hist)
        histmeans={}
        for t in hist:
            x=t.X[t.V]; y=centered(t.y[t.V]);w=1./(len(M)*len(hist)*len(x))
            blocks.append((x,centered(x),y,np.full(len(x),w)))
            for name,ret in zip(t.ix[t.V],y):histmeans.setdefault(name,[]).append(ret)
        recent[m]={k:np.mean(v) for k,v in histmeans.items() if len(v)>=12}
    x,b,y,w=map(np.concatenate,zip(*blocks))
    sd=np.sqrt(w@(x-w@x)**2)
    assert np.isclose(w.sum(),1.) and (sd>0).all()
    def fit(k):
        a=b[:,:k]/sd[:k]
        return np.linalg.solve((a.T*w)@a+.1*np.eye(k),(a.T*w)@y)/sd[:k]
    return fit(8),fit(10),recent,sizes,latest
def selected(t,h,a):
    k,j=t.sw.T if len(t.sw) else (np.array([],int),np.array([],int))
    dd=h[k]-h[j]
    b=a.iloc[1:].copy()
    if not len(b):return None
    b['diff']=dd;b['g']=dd*b.weight
    r=b[b.g>=b.g.max()-1.e-12].sort_values(['position','slot','challenger']).iloc[0]
    i=t.ix.get_loc(r.challenger);j=t.ix.get_loc(r.old)
    assert (i,j)==tuple(t.sw[int(r.name)-1])
    g=r.g;cost=r.cost
    yes=g>1.e-12 and g-cost>1.e-12 and not r.veto
    status='veto' if r.veto else ('nonpositive' if g<=1.e-12 else ('cost' if g-cost<=1.e-12 else 'accept'))
    return dict(pick=int(r.action),inc=r.old,other=r.keep,challenger=r.challenger,
                w=r.weight,cost=cost,spread=r['diff'],gross=g,veto=bool(r.veto),accept=bool(yes),status=status)
def forecast(db):
    ab=z.unpack('actions')
    locked={(m,d):a.sort_values('action').reset_index(drop=True) for (m,d),a in ab.groupby(z.D)}
    old=z.read('fit')
    coefs=[];ranks=[];dec=[];cov=[];probes=[]
    quarters=sorted({cut(t.dt) for t in db.values() if t.dt>='2022'})
    clock={m:[] for m in M}
    for q in quarters:
        b0,b1,prior,n,last=reg(db,q)
        o=old[old.cut==q].iloc[0]
        assert np.max(abs(b0-np.array([o['ridge_'+str(j)] for j in range(8)])))<1.e-11
        for m in M:
            coefs.append(dict(market=m,quarter=q,n=n[m],last=last[m],max_last=max(last.values()),**dict(zip(z.X+['peers','residual'],b1))))
        for t in sorted([t for t in db.values() if cut(t.dt)==q],key=lambda t:(t.dt,t.m)):
            m=t.m; info=dict(market=m,month=t.mo,date=t.dt)
            a=locked[m,t.dt]
            assert len(a)==1+len(t.sw)
            assert not (a.latest>=q).any()
            base=centered(t.x)@b0;ext=centered(t.X)@b1
            r=np.flatnonzero(t.ixp[:,0]>=0)
            cov.append(dict(**info,prev=t.prev,n=len(t.x),available=len(r),top10=(r<10).sum(),
                            fallback=t.arch,latest=max(last.values()),cut=q,clock=bool(t.prev<t.dt and max(last.values())<q)))
            scope=np.unique(np.r_[np.arange(10),t.ii[t.ii>=0]])
            for j in scope:
                ids=t.ixp[j];ids=ids[ids>=0];ticker=t.ix[j]
                ranks.append(dict(**info,ticker=ticker,pos=j+1,ridge=base[j],aug=ext[j],past=prior[m].get(ticker,0.),
                    peers='|'.join(t.ix[ids]),peer_rank=t.X[j,8],resid_rank=t.X[j,9]))
            for model,pred in [('ridge',base),('aug',ext)]:
                s=selected(t,pred,a)
                row=dict(**info,model=model,cut=q,pick=0,accept=False,veto=False,status=a.reason.iat[0],choices=len(a)-1)
                if s:
                    row.update(s)
                    if model=='ridge':
                        ref=a[a.projected].iloc[0]
                        assert ref.action==s['pick'] and abs(ref.raw-s['gross'])<1e-12
                    if model=='aug' and not s['veto']:
                        prior_set=[(u,r) for u,r in clock[m] if isinstance(u.end,str) and u.end<q and u.ready]
                        row['past_n']=len(prior_set)
                        if len(prior_set)>=12:
                            errors=[];labels=[]
                            for u,v in prior_set:
                                delta=u.y[u.ix.get_loc(v['challenger'])]-u.y[u.ix.get_loc(v['inc'])]
                                errors.append(delta-v['spread']); labels.append(v['w']*delta>v['cost'])
                            row['prob']=np.mean(s['w']*(s['spread']+np.array(errors))>s['cost'])
                            row['freq']=np.mean(labels)
                            row['last_event']=max(u.end for u,_ in prior_set)
                            assert row['last_event']<q
                        clock[m].append((t,s))
                dec.append(row)
    for key,rows in [('models',coefs),('coverage',cov),('forecast',ranks),('decisions',dec)]:
        write(rows,key)
    print('Locked',len(cov),len(dec),len(ranks))
def verify_prefix(db):
    # Refit on truncated history and perturb recent prices after the neighbor window.
    tests=[]
    for q in ['2022-01-01','2023-01-01','2024-01-01','2024-07-01','2025-01-01','2025-07-01','2026-01-01','2026-10-01']:
        full=reg(db,q);sub={k:t for k,t in db.items() if isinstance(t.end,str) and t.end<q}
        short=reg(sub,q)
        error=max(np.max(abs(a-b)) for a,b in zip(full[:2],short[:2]))
        assert error<1e-14 and short[2:]==full[2:]
        for m in M:
            t=next(t for t in db.values() if t.m==m and cut(t.dt)==q)
            h=t.h.copy();h[43:]*=np.exp(np.arange(21)[:,None]*.01)
            _,old=peers(t.h)
            newix,_=peers(h)
            assert np.array_equal(newix,t.ixp)
            tests.append(dict(market=m,quarter=q,last=short[-1][m],n=short[-2][m],fit_diff=error,neighbors_invariant=True))
    write(tests,'prefix')
if __name__=='__main__':
    db=setup();verify_prefix(db);forecast(db)
