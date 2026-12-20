"""ET176 · Differenze appaiate, interazioni e criteri di candidatura."""
import numpy as np,pandas as pd
from freeze import M,D,rd,save
def read(n):return rd(D/(n+'.csv'))
def join(n,ext='.csv'):
    return pd.concat([rd(D/(n+'_'+m+ext)) for m in M],ignore_index=True)
def bands(df,kind):
    df=df.dropna()
    n=len(df);x=df.to_numpy();means=x.mean(0)
    rng=np.random.default_rng(20261212);rows=[]
    for b in (6,3,12):
        ix=((rng.integers(0,n,(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        draws=x[ix].mean(1);sd=draws.std(0,ddof=1);z=sd>1.e-13
        critical=np.quantile((abs(draws[:,z]-means[z])/sd[z]).max(1),.95) if z.any() else np.nan
        for k,key in enumerate(df):
            estimate=means[k];half=critical*sd[k] if n>=24 and z[k] else np.nan
            rows.append(dict(family=kind,m=key[0],ref=key[1],block=b,months=n,estimate=estimate,sd=sd[k],crit=critical,lo=estimate-half,hi=estimate+half))
    return pd.DataFrame(rows)
def families(data):
    all_bands=[];stability=[];year=[]
    for name,obj in data.items():
        all_bands.append(bands(pd.DataFrame(obj),name))
        for (m,ref),series in obj.items():
            v=series.dropna();x=v.sort_values(ascending=False,kind='stable')
            stability.append(dict(family=name,m=m,ref=ref,n=len(x),mean=x.mean(),positive=(x>0).sum(),
                  zero=(x==0).sum(),best3=' '.join(x.index[:3]),without_best3=x.iloc[3:].mean(),without_worst3=x.iloc[:-3].mean()))
            for yr,t in v.groupby(v.index.str[:4]):
                year.append(dict(family=name,m=m,ref=ref,year=yr,n=len(t),mean=t.mean()))
    return pd.concat(all_bands,ignore_index=True),pd.DataFrame(stability),pd.DataFrame(year)

def run():
    A=join('account');par=join('parity');om=join('omit');qc=join('riconciliazione','.csv.gz')
    pm=join('mesi','.csv.gz');pm=pm[pm.month>='2024-01'].copy()
    assert len(pm)==3*5*4*34 and not pm.duplicated(['market','arm','scenario','month']).any()
    assert len(par)==24 and len(A)==60 and len(om)==2*(read('plans').A.ne(0).sum()+read('signals').B.sum())
    assert qc[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7 and qc.min_cash.min()>-1.e-7
    prior=rd('et175/accounts.csv')
    for arm in ('UNICA','F7'):
        new=A[A.arm==arm].sort_values(['m','sc']).reset_index(drop=True)
        old=prior[prior.arm==arm].sort_values(['m','sc']).reset_index(drop=True)
        pd.testing.assert_frame_equal(new,old,check_exact=True)
    for k,obj in [('accounts',A),('parity',par),('control',qc),('monthly',pm)]:save(obj,k+'.csv')
    margins=[];balance=[]
    for (m,sc),g in A.groupby(['m','sc'],sort=False):
        z=g.set_index('arm');r=z.cagr
        balance.append(dict(m=m,sc=sc,over_A=r.AB-r.A,over_B=r.AB-r.B,interaction=r.AB-r.A-r.B+r.UNICA))
        for a,row in z.iterrows():
            margins.append(dict(m=m,sc=sc,arm=a,cagr=row.cagr,maxdd=row.maxdd,orders=row.orders,exposure=row.exposure,
                      gain=row.cagr-r.UNICA,over_f7=row.cagr-r.F7,dd_change=row.maxdd-z.maxdd.UNICA,
                      orders_delta=row.orders-z.orders.UNICA,exp_change=row.exposure-z.exposure.UNICA))
    G=pd.DataFrame(margins);I=pd.DataFrame(balance)
    save(G,'gains.csv');save(I,'interaction.csv')
    base=G[G.sc=='base'].set_index(['m','arm'])
    seen={'A':read('pairs').set_index(['m','date']).played, 'B':read('weekly').set_index(['m','date']).played}
    om['played']=[seen[t.omit].loc[t.m,t.date] for t in om.itertuples()]
    om['over_U']=[t.cagr-base.loc[t.m,'UNICA'].cagr for t in om.itertuples()]
    om['impact']=[base.loc[t.m,t.arm].cagr-t.cagr for t in om.itertuples()]
    assert om.loc[~om.played,'impact'].abs().max()<1.e-10 if (~om.played).any() else True
    save(om,'omissions.csv')
    data={n:{} for n in ('spread','account','marginal','interaction')}
    local=read('pairs');rec=[]
    for m in M:
        sub=local[local.m.eq(m)&local.observed].set_index('month')
        data['spread'][m,'zero']=sub.null2-sub.rmse2
        data['spread'][m,'M2']=sub.m22-sub.rmse2
        x=pm[pm.market.eq(m)&pm.scenario.eq('base')].pivot(index='month',columns='arm',values='log')
        for k in ('A','B','AB'):
            series=x[k]-x.UNICA
            data['account'][m,k]=12*series
            d=series.sort_values(ascending=False,kind='stable')
            g=om[om.m.eq(m)&om.arm.eq(k)]
            rec.append(dict(m=m,arm=k,positive=(series>1.e-10).sum(),negative=(series< -1.e-10).sum(),
                    without_best3=np.expm1(d.iloc[3:].mean()*12),without_worst3=np.expm1(d.iloc[:-3].mean()*12),
                    omit_n=len(g),active_n=g.played.sum(),omit_min=g.over_U.min(),omit_max=g.over_U.max(),omit_wins=(g.over_U>0).sum(),
                    best=g.loc[g.impact.idxmax(),'date'],worst=g.loc[g.impact.idxmin(),'date']))
        data['marginal'][m,'AB-A']=12*(x.AB-x.A)
        data['marginal'][m,'AB-B']=12*(x.AB-x.B)
        data['interaction'][m,'AB-A-B+U']=12*(x.AB-x.A-x.B+x.UNICA)
    iv,st,ys=families(data)
    for key,obj in [('intervals',iv),('stability',st),('annual_log',ys),('robust',rec)]:save(obj,key+'.csv')
    rows=[];R=pd.DataFrame(rec)
    for arm in ('A','B','AB'):
        z=G[G.arm.eq(arm)];b=z[z.sc.eq('base')];r=R[R.arm.eq(arm)]
        u=iv[iv.family.eq('account')&iv.ref.eq(arm)&iv.block.eq(6)]
        fired=om[om.arm==arm].groupby(['m','omit']).played.sum()
        tests=dict(active=len(fired)==len(M)*len(arm) and (fired>0).all(),base=(b.gain>=.005).all(),f7=(b.over_f7>=0).all(),
              stress=(z[~z.sc.eq('base')].gain>=0).all(),drawdown=(z.dd_change>=-.01).all(),omit=(r.omit_min>0).all(),
              top3=(r.without_best3>0).all(),evidence=(u.lo>0).any(),no_harm=not (u.hi<0).any(),
              both=bool((I.loc[I.sc.eq('base'),['over_A','over_B']]>0).all().all()) if arm=='AB' else True)
        rows.append(dict(arm=arm,**tests,qualified=all(tests.values())))
    save(rows,'decision.csv')
    print(G[G.sc=='base'][['m','arm','cagr','gain','maxdd','dd_change','orders_delta','exposure']].round(5).to_string(index=False))
    print(R[['m','arm','omit_min','omit_max','omit_wins','best','worst','without_best3']].round(5).to_string(index=False))
if __name__=='__main__':run()
