from pathlib import Path
import numpy as np,pandas as pd
D=Path('et173')
markets=['USA','EU','TR']
def read(n):return pd.read_csv(D/n,float_precision='round_trip')
def merge(prefix,suffix='.csv'):
    return pd.concat([read(prefix+'_'+m+suffix) for m in markets],ignore_index=True)
def write(t,path):t.to_csv(D/(path+'.csv'),index=False)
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
A=read('ranking_month.csv')
A['month']=A.date.str[:7]
acc=merge('account');om=merge('omit');par=merge('parity')
months=merge('mesi','.csv.gz');months=months[months.month>='2024-01'].copy()
assert not months.duplicated(['market','arm','scenario','month']).any()
assert len(months)==34*24*3
write(acc,'accounts');write(par,'parity')
local={};econ={};delta=[];annual=[];stability=[];swaps=[];summary=[];weight=[]
for m in markets:
    z=A[A.m==m].set_index('month')
    local[m,'50']=z.R-.5;local[m,'ORIG']=z.R-z.orig
    base=acc[(acc.m==m)&(acc.sc=='base')].set_index('arm')
    prices=read('nav_'+m+'.csv.gz');fires=read('eseguiti_'+m+'.csv.gz')
    P=read('choices.csv');P=P[P.m==m]
    v=prices[(prices.scenario=='base')&(prices.arm=='R')]
    trades=fires[(fires.scenario=='base')&(fires.arm=='R')]
    for r in P[P.change].itertuples():
        span=v[(v.date>r.date)&v.event]
        stop=span.date.iloc[0] if len(span) else '2026-11-02'
        js=trades[(trades.date>=r.date)&(trades.date<stop)&(trades.ticker==r.new)]
        omit=om[(om.m==m)&(om.j==r.j)].iloc[0]
        swaps.append(dict(m=m,date=r.date,new=r.new,old=r.old,near=r.near,end=stop,
             target=v.loc[v.date.eq(r.date),['A','B'][r.slot]].iloc[0],bought=bool(js.notional.gt(0).any()),
             orders=len(js),stops=js.kind.eq('STOP').sum(),cagr_without=omit.cagr,
             impact=base.cagr.R-omit.cagr,without_vs_unica=omit.cagr-base.cagr.UNICA))
    for sc in ['base','cost','lag','joint']:
        s=acc[(acc.m==m)&(acc.sc==sc)].set_index('arm')
        b=months[(months.market==m)&(months.scenario==sc)].pivot(index='month',columns='arm',values='log')
        assert np.allclose(b.sum().loc[s.index],s.log,atol=1.e-10)
        if sc=='base':
            for ref in ('UNICA','F7'):econ[m,ref]=12*(b.R-b[ref])
        for yr,h in b.groupby(b.index.str[:4]):
            for arm in b.columns:
                annual.append(dict(m=m,sc=sc,year=yr,months=len(h),arm=arm,growth=np.expm1(h[arm].sum()),log_vs_unica=(h[arm]-h.UNICA).sum()))
        for arm,ref in [('R','UNICA'),('R','F7'),('R','NEAR'),('R50','U50'),('UNICA','U50'),('R','R50'),('UNICA','F7')]:
            d=b[arm]-b[ref];drop=d.nlargest(3)
            row=dict(m=m,arm=arm,ref=ref,sc=sc,cagr=s.cagr[arm],dcagr=s.cagr[arm]-s.cagr[ref],dmaxdd=s.maxdd[arm]-s.maxdd[ref],
                net_log=d.sum(),ann_log=12*d.mean(),ex_top3_log=d.sum()-drop.sum(),drop=','.join(drop.index),positive=(d>1.e-10).sum(),
                negative=(d< -1.e-10).sum(),changes=(abs(d)>1.e-10).sum(),extra_orders=s.orders[arm]-s.orders[ref],
                exposure_delta=s.exposure[arm]-s.exposure[ref],turnover_delta=s.turnover[arm]-s.turnover[ref])
            delta.append(row)
        effect=s.cagr.R-s.cagr.UNICA
        eqeffect=s.cagr.R50-s.cagr.U50
        weight.append(dict(m=m,sc=sc,selection=effect,selection_equal=eqeffect,interaction=eqeffect-effect,
                           sizing=s.cagr.UNICA-s.cagr.U50,sizing_R=s.cagr.R-s.cagr.R50))
        for d,r in b.iterrows():
            summary.append(dict(m=m,month=d,sc=sc,**r.to_dict(),diff=r.R-r.UNICA,diff_f7=r.R-r.F7,weight=r.UNICA-r.U50))
L=bands(pd.DataFrame(local),'rank');E=bands(pd.DataFrame(econ),'account')
allbands=pd.concat([L,E]);write(allbands,'intervals')
write(pd.DataFrame(annual),'annual');write(pd.DataFrame(weight),'interaction');write(pd.DataFrame(summary),'monthly_log')
X=pd.DataFrame(delta);W=pd.DataFrame(swaps)
write(X,'deltas');write(W,'attribution')
for m in markets:
    sub=X[(X.m==m)&(X.arm=='R')&(X.ref=='UNICA')].set_index('sc')
    w=W[W.m==m];g=L[(L.m==m)&(L.block==6)];f=E[(E.m==m)&(E.block==6)]
    stability.append(dict(m=m,rank_vs_both=(g.estimate>0).all(),rank_lower=(g.lo>0).sum(),base_half=sub.dcagr.base>=.005,
            cost=sub.dcagr.cost>=0,lag=sub.dcagr.lag>=0,joint=sub.dcagr.joint>=0,dd=(sub.dmaxdd>=-.01).all(),
            f7=X[(X.m==m)&(X.arm=='R')&(X.ref=='F7')&(X.sc=='base')].dcagr.iloc[0]>=0,
            minus_top3=sub.ex_top3_log.base>1.e-10,omission_min=w.without_vs_unica.min(),no_single_flip=w.without_vs_unica.min()>1.e-10,
            superior=(f.lo>0).sum(),inferior=(f.hi<0).sum(),with_purchase=w.bought.sum(),with_trade=(w.orders>0).sum(),switches=len(w)))
T=pd.DataFrame(stability);write(T,'gates')
print(T.to_string(index=False))
print(allbands[allbands.block==6][['family','m','ref','estimate','lo','hi']].round(6).to_string(index=False))
print(X[(X.sc=='base')&(((X.arm=='R')&(X.ref=='UNICA'))|((X.arm=='UNICA')&(X.ref=='U50')))].round(5).to_string(index=False))
print('Local simultaneous lower bounds by reference',L[L.block==6].groupby('ref').lo.max().to_dict())
print('Economic max lower, min upper',E[E.block==6].lo.max(),E[E.block==6].hi.min())
