"""F3. Controprova indipendente sul ramo G e sui piani effettivamente modificati."""
from infer import read,rd,save,D,M
import numpy as np,pandas as pd,sys
sys.path.insert(0,'et173')
from accounts import c,controls,read as qread
P=read('plans');a=read('accounts');out=[];events=[]
for m in M:
    s=a[(a.m==m)&(a.sc=='base')].set_index('arm')
    p=P[P.m==m].copy();p['pair']=['/'.join(sorted([u.fav,u.mate])) for u in p.itertuples()]
    z=p[p.G==1]
    ref=qread('nav').query('market==@m')
    models,h=controls(m,ref);pk,t=models['UNICA']
    d=pk.days;i=pk.q['d1'][0];j=pk.q['d2'][0];ii=np.arange(len(t));mass=t[ii,i]+t[ii,j]
    active=(i!=j)&(t[ii,i]>1.e-10)&(t[ii,j]>1.e-10)
    dates=pk.plans.index
    dt=pd.Series(dates,index=dates).reindex(d,method='ffill').dt.strftime('%Y-%m-%d')
    nav=rd(D/('nav_'+m+'.csv.gz'));fills=rd(D/('eseguiti_'+m+'.csv.gz'))
    for arm in ['S','G']:
        sub=nav[(nav.arm==arm)&nav.scenario.eq('base')].set_index('date')
        base=nav[nav.arm.eq('UNICA')&nav.scenario.eq('base')].set_index('date')
        diff=abs(sub.A-base.A)>1.e-10
        for r in p[p[arm]==1].itertuples():
            use=(dt==r.date).to_numpy()&active
            dts=d[use].strftime('%Y-%m-%d')
            assert diff.reindex(dts).all()
            trade=fills[(fills.arm==arm)&fills.scenario.eq('base')&fills.date.isin(dts)]
            events.append(dict(m=m,date=r.date,arm=arm,fav=r.fav,mate=r.mate,days=len(dts),
                            start=dts[0] if len(dts) else '',end=dts[-1] if len(dts) else '',
                            fills=len(trade),stops=trade.kind.eq('STOP').sum()))
        assert diff.sum()==sum(v['days'] for v in events if v['arm']==arm and v['m']==m)
    def assess(keep,what,removed):
        q=t.copy()
        k=ii[dt.isin(keep.date).to_numpy()&active]
        q[k,i[k]]=.5*t[k,i[k]]+.25*mass[k]
        q[k,j[k]]=.5*t[k,j[k]]+.25*mass[k]
        res=c.run_native(pk,q,'base')
        metric=c.summary(res['nav'].loc['2024':])
        if what=='full':
            assert abs(metric['cagr']-s.cagr.G)<1.e-10
            old=nav[nav.arm.eq('G')&nav.scenario.eq('base')].nav.to_numpy()
            assert np.max(abs(res['nav'].to_numpy()-old))<1.e-7
        out.append(dict(m=m,omission=what,removed=removed,plans=len(keep),days=len(k),cagr=metric['cagr'],
                        vs_U=metric['cagr']-s.cagr.UNICA,maxdd=metric['maxdd']))
    assess(z,'full','')
    for key in ['date','fav','pair']:
        for name in z[key].unique():assess(z[z[key]!=name],key,name)
save(out,'concentration.csv');save(events,'effective.csv')
print(pd.DataFrame(out).round(6).to_string(index=False))
