"""ET174 D. Ricalcolo Q nativo con stato dal 2020. Dipendenza dal controllo europeo documentata da ET173."""
import sys
import numpy as np,pandas as pd
from freeze import rd,D,save,G
sys.path.insert(0,'et173')
from accounts import c,controls,read,parity
ARMS=['UNICA','F7','H22','P22','I22','HALL']+[a+ij for a in ('H','P') for ij in G if ij!='22']
def run(m,second=False):
    arms=['UNICA','F7','M2','M1','M0','INV2'] if second else ARMS
    key='conflict2' if second else 'x22'
    prefix='f_' if second else ''
    ref=read('nav').query('market==@m')
    fills=read('eseguiti').query('market==@m')
    models,h=controls(m,ref);pk,t=models['UNICA']
    P=rd(D/'plans.csv',parse_dates=['date','known']).query('m==@m').set_index('date')
    if second:
        new=rd(D/'balance_plan.csv',parse_dates=['date']).query('m==@m').set_index('date')
        assert (new.loc[P.index,['fav','mate']]==P[['fav','mate']]).all().all()
        P=P.join(new[['conflict0','conflict1','conflict2']])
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
        use=pd.Series(1.,index=P.index) if name=='HALL' else P['conflict'+name[-1] if second else 'x'+name[1:]].copy()
        if omit is not None:use.loc[omit]=0
        alpha=use.reindex(which,fill_value=0).to_numpy()*{'M':.5,'H':.5,'P':1.,'I':2.}[name[0]]
        k=ii[used&(alpha>0)]; x=t.copy()
        for id in (a,b):
            x[k,id[k]]+=alpha[k]*(mass[k]/2-x[k,id[k]])
        assert np.allclose(x.sum(1),1,atol=1.e-10) and np.array_equal(x[:,-2:],t[:,-2:])
        assert x.min()>=-1.e-10 and np.array_equal(x[~used],t[~used])
        return pk,x
    qc=[];rows=[];omits=[];tapes=[];cache={}
    files={k:[] for k in ['eseguiti','nav','mesi','riconciliazione']}
    for arm in arms:
        model,tape=variant(arm)
        tag='F7' if arm=='F7' else hash(tape.tobytes())
        if tag in cache:
            source,other=cache[tag]
            assert np.array_equal(tape,other)
            for sc in c.CASES:
                old=next(r for r in rows if r['arm']==source and r['sc']==sc)
                rows.append(dict(old,arm=arm))
                for k,L in files.items():
                    z=L[arms.index(source)*len(c.CASES)+list(c.CASES).index(sc)].copy()
                    if 'arm' in z:z['arm']=arm
                    L.append(z)
            tapes.append([m,arm,source]);continue
        cache[tag]=[arm,tape];tapes.append([m,arm,arm])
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
    for dt,r in P[P[key]==1].iterrows():
        res=c.run_native(*variant('M2' if second else 'H22',dt),'base')
        u=res['nav'].loc['2024':];s=c.summary(u)
        omits.append(dict(m=m,date=dt,fav=r.fav,mate=r.mate,days=np.sum((which==dt)&used),**s))
    for k,L in files.items():save(pd.concat(L,ignore_index=True),prefix+k+'_'+m+'.csv.gz')
    save(pd.DataFrame(omits),prefix+f'omit_{m}.csv')
    save(pd.DataFrame(rows),prefix+f'account_{m}.csv')
    save(pd.DataFrame(tapes,columns=['m','arm','source']),prefix+f'identity_{m}.csv')
    save(pd.DataFrame(qc,columns='m arm sc dates fills err_nav_cash err_fill err_weight'.split()),prefix+f'parity_{m}.csv')
if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='F')
