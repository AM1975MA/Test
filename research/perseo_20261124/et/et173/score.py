"""Evaluate strictly after the freeze manifest. Prices from ET166 for A/B, Q-D2 for accounts."""
import sys
import numpy as np
import pandas as pd
from pathlib import Path
sys.path.insert(0,'et166')
from data import prices
D=Path('et173')
read=lambda n:pd.read_csv(D/(n+'.csv.gz'),float_precision='round_trip')
F=read('features');PP=read('pairs');OP=read('options')
P=pd.read_csv(D/'choices.csv',float_precision='round_trip')
records=[];events=[];opts=[]
def hit(f,r):return .5+.5*np.sign(f)*np.sign(r)
for m in ('USA','EU','TR'):
    a=np.load(f'et172/{m}20.npy',mmap_mode='r')
    starts=np.r_[0,np.flatnonzero(np.diff(a[:,0]))+1]
    dates,names,o,c,v=prices(m)
    del c
    plans=P[P.m==m].sort_values('j')
    last=-1
    for p in plans.itertuples():
        j=p.j
        sub=F[(F.market==m)&(F.j==j)].sort_values('loc').reset_index(drop=True)
        pair=PP[(PP.m==m)&(PP.j==j)]
        z=a[starts[j-24]:starts[j-24]+len(sub)]
        i=int(z[0,1]);cut=i+19; nonoverlap=i>last
        if nonoverlap:last=cut
        ids=sub.idx.to_numpy()
        assert np.array_equal(sub['loc'],np.arange(len(sub))) and np.array_equal(z[:,2],ids)
        assert np.array_equal(names[ids],sub.ticker) and (z[:,0]==j).all() and (z[:,1]==i).all()
        assert np.allclose(z[:,11],sub.R,atol=1.e-12) and np.allclose(z[:,5:8].sum(1),z[:,8],equal_nan=True)
        x,y=pair.x.to_numpy(),pair.y.to_numpy()
        assert len(x)==p.pairs and (x<y).all()
        valid=np.isfinite(z[x,8]+z[y,8]);x=x[valid];y=y[valid]
        def dif(b):return np.asarray(b)[x]-np.asarray(b)[y]
        actual=dif(z[:,8]);residual=dif(z[:,7]);r=dif(sub.R)
        b=dif(-sub.position)
        same=(np.sign(b)==np.sign(r))
        meta=dict(m=m,j=j,date=p.date,end=dates[cut].date() if cut<len(dates) else None,nonoverlap=nonoverlap,year=int(p.date[:4]))
        row=dict(**meta,lines=len(sub),representatives=p.reps,risk_ready=p.risk_reps,
            available=p.pairs,scored=len(x),unique_matched=len(np.unique(np.r_[pair.x,pair.y])),
            unique_scored=len(np.unique(np.r_[x,y])),ties=int((actual==0).sum()),disagree=(~same).sum())
        if len(x):
            row.update(R=hit(r,actual).mean(),orig=hit(b,actual).mean(),direct=hit(dif(sub.direct),actual).mean(),
                full=hit(dif(sub.combined),actual).mean(),R_res=hit(r,residual).mean(),orig_res=hit(b,residual).mean(),
                avg_log_spread=np.mean(np.sign(r)*actual),dispersion=actual.std(),mae_gap=np.mean(abs(actual-r)),
                avg_abs_beta=np.mean(abs(dif(sub.bm))),avg_abs_beta_group=np.mean(abs(dif(sub.bg))),
                avg_log_risk=np.mean(abs(dif(np.log(sub.sig)))),R_dis=hit(r[~same],actual[~same]).mean() if (~same).any() else np.nan)
        records.append(row)
        until=plans[plans.j==j+1].date.iloc[0] if j<57 else '2026-11-02'
        end=dates.get_loc(until)
        for t in OP[(OP.m==m)&(OP.j==j)].itertuples():
            x,y=t.x,t.y
            assert sub.ticker[x]==[p.a,p.b][t.slot] and sub.ticker[y]==t.challenger and t.x!=t.y
            assert abs(sub.R[y]-sub.R[x]-t.margin)<1.e-12
            out=bool(p.change and t.slot==p.slot and t.challenger==p.new)
            aa=ids[[x,y]]
            ok=bool(np.all((v[[i,end]][:,aa]>0)&(o[[i,end]][:,aa]>0)))
            log=np.log(o[end,aa]/o[i,aa]) if ok else [np.nan]*2
            total=z[y,8]-z[x,8]; res=z[y,7]-z[x,7]
            row=dict(**meta,old=sub.ticker[x],new=t.challenger,chosen=out,
                near=bool(p.change and t.slot==p.slot and p.near==t.challenger),forecast=t.margin,
                total=total,residual=res,sq=(t.margin-total)**2,sq_null=total**2,month=log[1]-log[0],month_end=until)
            opts.append(row)
            if out:events.append(row)
A=pd.DataFrame(records);B=pd.DataFrame(events);O=pd.DataFrame(opts)
assert len(O)==P.options.sum() and len(B)==P.change.sum()
A.to_csv(D/'ranking_month.csv',index=False)
B.to_csv(D/'switches.csv',index=False)
O.to_csv(D/'options_scored.csv',index=False)
cols=['R','orig','direct','full','R_res','orig_res','avg_log_spread','dispersion','R_dis','avg_abs_beta','avg_abs_beta_group','avg_log_risk']
agg=[]
for m,p in A.groupby('m',sort=False):
    for sample,f in [('all',p),('nonoverlap',p[p.nonoverlap]),*p.groupby('year')]:
        agg.append(dict(m=m,sample=sample,months=f.R.count(),**f[['available','scored','disagree','unique_scored','unique_matched']].sum(),**f[cols].mean()))
ag=pd.DataFrame(agg);ag.to_csv(D/'ranking.csv',index=False)
details=[]
for kind,s in [('chosen',B),('all',O),('near',O[O.near]),('below_threshold',O[O.forecast<=.003])]:
    for m,p in s.groupby('m'):
        q=p.dropna(subset=['total']);r=p.dropna(subset=['month'])
        details.append(dict(m=m,kind=kind,cases=len(p),valid=len(q),win=(q.total>0).sum(),above30=(q.total>.003).sum(),
            signed_accuracy=hit(q.forecast,q.total).mean(),months=q.date.nunique(),monthly_valid=len(r),monthly_win=(r.month>0).sum(),
            monthly_gain=r.month.mean(),**q[['forecast','total','residual','sq','sq_null']].mean()))
pd.DataFrame(details).to_csv(D/'selection.csv',index=False)
print(ag[ag['sample'].isin(['all','nonoverlap'])].round(5).to_string(index=False))
print(pd.DataFrame(details).query("kind=='chosen'").round(6).to_string(index=False))
