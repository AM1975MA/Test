"""Ricalcolo da zero delle posizioni giornaliere come ET174, con la sola matrice di segnali congelata."""
from shared import *
import sys
sys.path.insert(0,'et173')
from accounts import c,controls,read as native,parity
def run(m):
    check('et179/frozen.sha256')
    ref=native('nav').query('market==@m')
    fills=native('eseguiti').query('market==@m')
    models,h=controls(m,ref);pk,t=models['UNICA']
    P=rd(D/'decisions.csv',parse_dates=['date','known']).query('m==@m').set_index('date')
    assert len(P)==34 and P.index.is_unique and (P.known<P.index).all()
    assert (pk.plans.loc[P.index,['a','b']]==P[['a','b']]).all().all()
    a,b=pk.q['d1'][0],pk.q['d2'][0]; ii=np.arange(len(t));days=pk.days
    assert all(days[pk.q['events']].isin(pk.plans.index))
    cal=pk.plans.index;assert cal.is_unique and cal.is_monotonic_increasing
    active=(a!=b)&(t[ii,a]>1.e-10)&(t[ii,b]>1.e-10)&(days>=P.index.min())&(days<pd.Timestamp('2026-11-02'))
    mass=t[ii,a]+t[ii,b]
    which=pd.Series(cal,index=cal).reindex(days,method='ffill')
    used=active & which.isin(P.index).to_numpy()
    wb=np.where(P.fav==P.a,P.w_fav,1-P.w_fav)
    expected=pd.Series(wb,index=P.index).reindex(which).to_numpy()
    assert np.allclose(t[ii,a][used],(mass*expected)[used],rtol=0,atol=1.e-10)
    def variant(name,omit=None):
        if name in models:return models[name]
        use=P[name].copy()
        if omit is not None:use.loc[omit]=P.loc[omit,'H11'] if name=='H21' else 0
        alpha=use.reindex(which,fill_value=0).to_numpy()*.5
        k=ii[used&(alpha>0)]; x=t.copy()
        for id in (a,b):x[k,id[k]]+=alpha[k]*(mass[k]/2-x[k,id[k]])
        assert np.allclose(x.sum(1),1,atol=1.e-10) and np.array_equal(x[:,-2:],t[:,-2:])
        assert x.min()>=-1.e-10 and np.array_equal(x[~used],t[~used])
        return pk,x
    qc=[];rows=[];omits=[];tapes=[];cache={}
    files={k:[] for k in ['eseguiti','nav','mesi','riconciliazione']}
    for arm in ARMS:
        model,tape=variant(arm)
        for sc in c.CASES:
            res=c.run_native(model,tape,sc)
            f=c.ledger(m,arm,sc,res,h)
            if arm in ('F7','UNICA'):
                quality=parity(arm,sc,f['nav'],f['eseguiti'],ref,fills)
                qc.append([m,arm,sc,len(f['nav']),len(f['eseguiti']),*quality])
            for k in files:files[k].append(f[k])
            u=res['nav'].loc['2024':];s=c.summary(u)
            j=f['eseguiti'].query("date >= '2024-01-01'")
            v=f['nav'].iloc[:-1].query("date >= '2024-01-01'")
            uw=u.lt(u.cummax());dd=u/u.cummax()-1
            r=dict(m=m,arm=arm,sc=sc,**s,orders=len(j),fees=j.fee.sum(),stops=j.kind.eq('STOP').sum(),
                   reentries=v.reentries.sum(),slip=j.stop_slip.sum(),turnover=(j.notional.abs()/j.date.map(u)).sum()/(2*s['years']),
                   exposure=v.exposure_open.mean(),underwater=uw.sum(),longest=uw.groupby((~uw).cumsum()).cumsum().max(),
                   dd_date=dd.idxmin(),stale=v.stale_open.sum(),volume_flags=j.volume_flag.sum(),blocked=v.blocked.sum())
            rows.append(r)
            if sc=='base':print(m,arm,round(s['cagr'],5),round(s['maxdd'],5),len(j),flush=True)
    for arm in ['H21','N']:
        affected=P.H21!=P.H11 if arm=='H21' else P.N==1
        for dt,r in P[affected].iterrows():
            res=c.run_native(*variant(arm,dt),'base')
            u=res['nav'].loc['2024':];s=c.summary(u)
            omits.append(dict(m=m,arm=arm,date=dt,category='N' if r.N else 'R',days=np.sum((which==dt)&used),**s))
    for k,L in files.items():save(pd.concat(L,ignore_index=True),k+'_'+m+'.csv.gz')
    if not omits:omits=pd.DataFrame(columns=['m','arm','date','category','days']+list(s))
    save(omits,f'omitted_{m}.csv')
    save(rows,f'account_{m}.csv')
    save(pd.DataFrame(qc,columns='m arm sc dates fills err_nav_cash err_fill err_weight'.split()),f'parity_{m}.csv')
if __name__=='__main__':run(sys.argv[1])
