"""ET175 E. Coppie mensili, bande simultanee, prove di dipendenza e giudizi."""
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
    U=read('scores');P=read('plans');R=read('pairs')
    A=join('account');par=join('parity');om=join('omit');qc=join('riconciliazione','.csv.gz')
    pm=join('mesi','.csv.gz');pm=pm[pm.month>='2024-01'].copy()
    assert len(pm)==3*10*4*34 and not pm.duplicated(['market','arm','scenario','month']).any()
    assert len(par)==24 and len(A)==120 and len(om)==P.S.sum()
    assert qc[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7 and qc.min_cash.min()>-1.e-7
    prior=rd('et174/accounts.csv')
    comp=[]
    for arm in ('UNICA','F7','H22'):
        new=A[A.arm==arm].sort_values(['m','sc']).reset_index(drop=True)
        old=prior[prior.arm==arm].sort_values(['m','sc']).reset_index(drop=True)
        pd.testing.assert_frame_equal(new,old,check_exact=True)
        for j in new.itertuples():comp.append(dict(m=j.m,sc=j.sc,arm=j.arm,verified=True))
    for k,obj in [('accounts',A),('parity',par),('check174',comp),('control',qc),('identity',join('identity'))]:
        save(obj,k+'.csv')
    fam={k:{} for k in ('three','binary','choice','econ')}
    effects=[];matrix=[];year=[];single=[];track=[];loc=[];choice=[]
    for m in M:
        a=U[(U.m==m)&(U.group=='main')].set_index('month')
        p=P[P.m==m];r=R[(R.m==m)&R.valid].set_index('month')
        for k,t in [('three','br'),('binary','bi')]:
            for ctl in ('T','V'):
                fam[k][m,ctl]=a[t+ctl]-a[t+'S']
                loc.append(dict(m=m,test=k,ref=ctl,ref_error=a[t+ctl].mean(),new_error=a[t+'S'].mean(),
                       reduction=1-a[t+'S'].mean()/a[t+ctl].mean(),months=a[t+'S'].count()))
        for ctl,column in [('UNICA','hit'),('V','hitV')]:
            fam['choice'][m,ctl]=r.hitS-r[column]
        for k in ('E','T','V','S','G','H22'):
            flag=p.set_index('date')[k]
            t=r[flag.reindex(r.date).to_numpy()==1]
            choice.append(dict(m=m,arm=k,plans=flag.sum(),valid=len(t),changed_vs_V=(p[k]!=p.V).sum(),
                       fav_wins=t.hit.sum(),n=len(r),fav_rate=r.hit.mean(),rule_rate=r['hit'+k].mean(),
                       saved=t['delta'+k].clip(lower=0).sum(),lost=-t['delta'+k].clip(upper=0).sum(),
                       spread=t.spread.mean(),acc=t.label.eq(0).sum(),rev=t.label.eq(1).sum(),slow=t.label.eq(2).sum(),
                       unclassified=t.label.lt(0).sum(),reversal_but_win=t[t.label.eq(1)].hit.sum()))
        for sc in ('base','cost','lag','joint'):
            c=A[(A.m==m)&(A.sc==sc)].set_index('arm')
            u=pm[(pm.market==m)&(pm.scenario==sc)].pivot(index='month',columns='arm',values='log').sort_index()
            assert np.allclose(u.sum().loc[c.index],c.log,rtol=0,atol=1.e-10)
            if sc=='base':
                base=c
                for ref in ('UNICA','F7'):fam['econ'][m,ref]=12*(u.S-u[ref])
                track.append(u.reset_index().assign(m=m))
            for arm,x in c.iterrows():
                matrix.append(dict(m=m,arm=arm,sc=sc,cagr=x.cagr,dd=x.maxdd,vs_u=x.cagr-c.cagr.UNICA,
                           vs_f=x.cagr-c.cagr.F7,vs_H22=x.cagr-c.cagr.H22,dd_worse=c.maxdd.UNICA-x.maxdd,
                           orders=x.orders,stops=x.stops,exposure=x.exposure,turn=x.turnover,fees=x.fees))
            w=c.cagr
            effects.append(dict(m=m,sc=sc,always=w.E-w.UNICA,trend=w['T']-w.E,ratio=w.V-w['T'],
                          side=w.S-w.V,total=w.S-w.UNICA,interaction_H22=w.G-w.S-w.H22+w.UNICA,boost=w.B-w.S))
            for yr,t in u.groupby(u.index.str[:4]):
                for k,v in t.items():
                    year.append(dict(m=m,sc=sc,year=yr,n=len(v),arm=k,growth=np.expm1(v.sum()),
                              diff=np.exp(v.sum())-np.exp(t.UNICA.sum())))
        for x in om[om.m==m].itertuples():
            pair=R[(R.m==m)&(R.date==x.date)].iloc[0]
            single.append(dict(m=m,date=x.date,fav=x.fav,mate=x.mate,days=x.days,ratio=pair.ratio,old=pair.old,
                   label=pair.label,spread=pair.spread,without=x.cagr,without_vs_u=x.cagr-base.cagr.UNICA,impact=base.cagr.S-x.cagr))
    I,L,Y=families(fam);H=pd.DataFrame(matrix);O=pd.DataFrame(single)
    for k,obj in [('rates',loc),('choices',choice),('gains',H),('annual',year),('omissions',O),('effects',effects),
                  ('monthly',pd.concat(track)),('intervals',I),('stability',L),('local_year',Y)]:
        save(obj,k+'.csv')
    gates=[]
    for k in ('three','binary','choice'):
        for ref,u in L[L.family==k].groupby('ref'):
            sub=I[(I.family==k)&(I.ref==ref)&(I.block==6)]
            for j in u.itertuples():gates.append([k,j.m,ref,'vantaggio',j.mean,'> 0',j.mean>0])
            gates.append([k,'tutti',ref,'almeno un limite inferiore positivo',sub.lo.max(),'> 0',sub.lo.max()>0])
    for m in M:
        c=H[(H.m==m)&(H.arm=='S')].set_index('sc')
        o=O[O.m==m].without_vs_u.min()
        b=L[(L.m==m)&(L.family=='econ')&(L.ref=='UNICA')].without_best3.iloc[0]
        for rule,x,limit,passed in [('CAGR base',c.vs_u.base,'>= 0.005',c.vs_u.base>=.005),
                       ('CAGR vs F7',c.vs_f.base,'>= 0',c.vs_f.base>=0),
                       ('min stress',c.vs_u.drop('base').min(),'>= 0',c.vs_u.drop('base').min()>=0),
                       ('max danno DD',c.dd_worse.max(),'<= 0.01',c.dd_worse.max()<=.01),
                       ('omissioni',o,'> 0',o>0),('senza tre mesi migliori, log annuo',b,'> 0',b>0)]:
            gates.append(['econ',m,'F7' if 'F7' in rule else 'UNICA',rule,x,limit,passed])
    sub=I[(I.family=='econ')&(I.ref=='UNICA')&(I.block==6)]
    gates.append(['econ','tutti','UNICA','almeno un limite inferiore positivo',sub.lo.max(),'> 0',sub.lo.max()>0])
    gates.append(['econ','tutti','UNICA','nessun limite superiore negativo',sub.hi.min(),'>= 0',sub.hi.min()>=0])
    gates=pd.DataFrame(gates,columns='family m ref test value threshold passed'.split())
    save(gates,'gates.csv')
    print(gates.groupby('family').passed.agg(['sum','count','all']))
    print(I[I.block.eq(6)][['family','m','ref','months','estimate','lo','hi']].round(5).to_string(index=False))
    print(H[H.arm=='S'].iloc[:,:9].round(5).to_string(index=False))
if __name__=='__main__':run()
