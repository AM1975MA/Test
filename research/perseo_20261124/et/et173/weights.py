"""ET173F. Isolate exposure-neutral orientation and reinforcement of the incumbent pair."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from accounts import D,c,controls,read,save,carica,parity
def local(m,S):
    a=carica(m);dates=pd.DatetimeIndex(a['dates']);names=pd.Index(a['names'])
    rows=[]
    for d,r in S.iterrows():
        if not pd.Timestamp('2022-01-01')<=d<pd.Timestamp('2026-11-02'):continue
        end=min(next((t for t in S.index if t>d),pd.Timestamp('2026-11-02')),pd.Timestamp('2026-11-02'))
        i,j=dates.get_loc(d),dates.get_loc(end)
        x,y=names.get_indexer([r.a,r.b]);assert min(x,y)>=0 and i<j
        if r.F7<.5:x,y=y,x
        op=a['open'][[i,j]][:,[x,y]];v=a['volume'][[i,j]][:,[x,y]]
        valid=np.isfinite(op).all() and (op>0).all() and (v>0).all()
        delta=np.diff(np.log(op),axis=0)[0] if valid else [np.nan]*2
        rows.append(dict(m=m,date=d,end=end,fav=names[x],other=names[y],confirmed=abs(r.CERTEZZA-.5)>.20,
                         valid=valid,days=j-i,spread=delta[0]-delta[1]))
    pd.DataFrame(rows).to_csv(D/f'weight_local_{m}.csv',index=False)
def run(m):
    ref=read('nav').query('market==@m')
    fills=read('eseguiti').query('market==@m')
    models,h=controls(m,ref);pk,t=models['UNICA']
    S=pd.read_csv('q172/inputs/Perseo_F29/results/signals.csv',parse_dates=['date','known'],float_precision='round_trip',
                  usecols=['market','date','known','a','b','F7','CERTEZZA']).query('market==@m').set_index('date')
    assert (S.known<S.index).all() and S.index.is_unique and S.index.is_monotonic_increasing
    assert (S[['a','b']]==pk.plans.loc[S.index,['a','b']]).all().all()
    assert ((S.F7>.5)==(S.CERTEZZA>.5)).all()
    a,b=pk.q['d1'][0],pk.q['d2'][0];ii=np.arange(len(t));days=pk.days
    mask=(a!=b)&(t[ii,a]>1.e-10)&(t[ii,b]>1.e-10)&(days>=pd.Timestamp('2022-01-01'))
    mass=t[ii,a]+t[ii,b]
    known=S.reindex(days,method='ffill');assert known.F7[mask].notna().all()
    assert np.allclose(t[ii,a][mask],(mass*known.CERTEZZA.to_numpy())[mask],atol=1.e-10)
    local(m,S)
    rows=[];months=[];daily=[];executed=[];checks=[]
    for arm,w in [('U',None),('B',known.F7.to_numpy()),('P',np.full(len(t),.5)),('I',1-known.CERTEZZA.to_numpy())]:
        x=t.copy()
        if arm!='U':
            k=ii[mask];x[k,a[k]]=mass[k]*w[k];x[k,b[k]]=mass[k]*(1.-w[k])
        assert np.allclose(t[:,-2:],x[:,-2:]) and np.allclose(x.sum(1),1) and np.all(x>=-1.e-10)
        for sc in c.CASES:
            res=c.run_native(pk,x,sc)
            f=c.ledger(m,arm,sc,res,h)
            if arm=='U':parity('UNICA',sc,f['nav'],f['eseguiti'],ref,fills)
            months.append(f['mesi']);daily.append(f['nav']);executed.append(f['eseguiti']);checks.append(f['riconciliazione'])
            v=res['nav'];d1=v.loc['2022':].index[0];d2=v.loc['2024':].index[0]
            for label,start,end in [('58',d1,v.index[-1]),('24',d1,d2),('34',d2,v.index[-1])]:
                u=v.loc[start:end];s=c.summary(u)
                j=f['eseguiti'];j=j[(j.date>=start)&(j.date<end)]
                nv=f['nav'];nv=nv[(nv.date>=start)&(nv.date<end)]
                rows.append(dict(m=m,arm=arm,sc=sc,period=label,**s,orders=len(j),fees=j.fee.sum(),
                       slip=j.stop_slip.sum(),stops=j.kind.eq('STOP').sum(),exposure=nv.exposure_open.mean(),
                       turnover=(j.notional.abs()/j.date.map(u)).sum()/(2*s['years'])))
    for n,hist in [('nav',daily),('fills',executed),('month',months),('check',checks)]:save(hist,'weight_'+n+'_'+m)
    pd.DataFrame(rows).to_csv(D/f'weight_{m}.csv',index=False)
def bands(df,kind):
    df=df.dropna()
    n=len(df);x=df.to_numpy();means=x.mean(0)
    rng=np.random.default_rng(20261212);rows=[]
    for b in (6,3,12):
        ix=((rng.integers(0,n,(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        draws=x[ix].mean(1);sd=draws.std(0,ddof=1);z=sd>1.e-13
        critical=np.quantile((abs(draws[:,z]-means[z])/sd[z]).max(1),.95)
        for k,key in enumerate(df):
            estimate=means[k];half=critical*sd[k] if n>=24 and z[k] else np.nan
            rows.append(dict(family=kind,m=key[0],ref=key[1],block=b,months=n,estimate=estimate,sd=sd[k],crit=critical,lo=estimate-half,hi=estimate+half))
    return pd.DataFrame(rows)

def compare():
    markets=['USA','EU','TR']
    def union(k='',ext='.csv'):return pd.concat([pd.read_csv(D/f'weight{k}_{m}{ext}',float_precision='round_trip') for m in markets],ignore_index=True)
    stats=union();monthly=union('_month','.csv.gz');log={};out=[];hits=[]
    for m in markets:
        loc=union('_local');loc=loc[loc.m==m]
        for name,g in [('all',loc),('confirmed',loc[loc.confirmed]),('base',loc[~loc.confirmed])]:
            hits.append(dict(m=m,group=name,n=len(g),valid=g.spread.count(),wins=(g.spread>0).sum(),mean=g.spread.mean(),
                median=g.spread.median(),ex3=(g.spread.sort_values().dropna().iloc[:-3]).mean()))
        for sc in c.CASES:
            z=stats[(stats.m==m)&(stats.sc==sc)]
            q=monthly[(monthly.market==m)&(monthly.scenario==sc)].pivot(index='month',columns='arm',values='log')
            assert len(q)==58
            for period,r in z.groupby('period'):
                r=r.set_index('arm');l=q.iloc[:24] if period==24 else q.iloc[24:] if period==34 else q
                assert np.allclose(l.sum().loc[r.index],r.log)
                for a,b in [('B','P'),('U','B'),('U','I'),('U','P')]:
                    d=l[a]-l[b]
                    if period==58 and sc=='base' and a+b!='UP':log[m,a+b]=12*d
                    out.append(dict(m=m,sc=sc,period=period,contrast=a+b,dcagr=r.cagr[a]-r.cagr[b],dmaxdd=r.maxdd[a]-r.maxdd[b],
                                    log=d.sum(),ann_log=12*d.mean(),ex1=d.sum()-d.max(),ex3=d.sum()-d.nlargest(3).sum(),
                                    best=','.join(d.nlargest(3).index),exposure=r.exposure[a]-r.exposure[b],orders=r.orders[a]-r.orders[b]))
    ci=bands(pd.DataFrame(log),'weights')
    deltas=pd.DataFrame(out);H=pd.DataFrame(hits)
    for n,f in [('paths',stats),('effects',deltas),('intervals',ci),('direction',H)]:f.to_csv(D/f'weight_{n}.csv',index=False)
    print(stats.query('period==58 and sc=="base"').pivot(index='m',columns='arm',values='cagr'))
    print(deltas.query('sc=="base" and period==58').round(5).to_string(index=False))
    print(ci.query('block==6').round(5).to_string(index=False));print(H.round(5).to_string(index=False))
if __name__=='__main__':
    if sys.argv[1]=='summary':compare()
    else:run(sys.argv[1])
