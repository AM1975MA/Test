"""ET175 D. Confronti nativi con pesi di slot e riserve UNICA."""
import sys
import numpy as np,pandas as pd
from freeze import rd,D,save
sys.path.insert(0,'et173')
from accounts import c,controls,read,parity
ARMS=['UNICA','F7','H22','S','T','V','E','P','G','B']
def annotate(P,files):
    """Etichette ET175 derivate dopo il ricalcolo Q. Nessuna modifica a patrimoni, pesi od ordini."""
    nav=files['nav'];mes=files['mesi'];orders=files['eseguiti'];rec=files['riconciliazione']
    for k in ('nav','eseguiti'):
        f=files[k]
        f['q_action']=f.action;f['plan_date']=''
    mes['q_intervention']=mes.intervention;mes['q_decision']=mes.decision
    rec['first_target_change']=''
    for sc in c.CASES:
        ref=nav[(nav.arm=='UNICA')&(nav.scenario==sc)].reset_index(drop=True)
        dates=pd.DatetimeIndex(ref.date)
        # In ritardo anche gli eventi di Q sono spostati. Risalire al piano non ritardato.
        anchor=nav[(nav.arm=='UNICA')&(nav.scenario=='base')]
        starts=pd.DatetimeIndex(anchor.loc[anchor.event.astype(bool),'date'])
        origin=pd.Series(starts,index=starts).reindex(dates,method='ffill')
        if c.CASES[sc][1]:origin=origin.shift()
        for arm in [k for k in ARMS if k not in ('F7','UNICA')]:
            ix=(nav.arm==arm)&(nav.scenario==sc)
            v=nav[ix].reset_index(drop=True)
            assert v.date.equals(ref.date)
            changed=(v.A-ref.A).abs().gt(1.e-10).to_numpy()
            actions=P[arm].reindex(origin,fill_value=0).to_numpy()
            assert (actions[changed]!=0).all()
            codes=np.where(changed,actions,0)
            code=pd.Series(codes,index=dates)
            label=pd.Series(np.where(changed,origin.dt.strftime('%Y-%m-%d'),''),index=dates)
            nav.loc[ix,'action']=codes;nav.loc[ix,'plan_date']=label.to_numpy()
            jj=(orders.arm==arm)&(orders.scenario==sc)
            orders.loc[jj,'action']=orders.loc[jj,'date'].map(code).to_numpy()
            orders.loc[jj,'plan_date']=orders.loc[jj,'date'].map(label).to_numpy()
            mm=(mes.arm==arm)&(mes.scenario==sc)
            choices=P.index[P[arm]!=0]
            mes.loc[mm,'decision']=mes.loc[mm,'month'].isin(choices.strftime('%Y-%m'))
            mes.loc[mm,'intervention']=mes.loc[mm,'month'].isin(dates[changed].strftime('%Y-%m'))
            rr=(rec.arm==arm)&(rec.scenario==sc)
            if len(choices):rec.loc[rr,'first_decision']=str(choices.min().date())
            if changed.any():rec.loc[rr,'first_target_change']=str(dates[changed].min().date())
            q=(v.nav-ref.nav).abs().gt(1.e-7)
            if q.any():rec.loc[rr,'first_path_difference']=str(dates[q].min().date())
    return files
def run(m):
    arms=ARMS;key='S';prefix=''
    ref=read('nav').query('market==@m')
    fills=read('eseguiti').query('market==@m')
    models,h=controls(m,ref);pk,t=models['UNICA']
    P=rd(D/'plans.csv',parse_dates=['date','known']).query('m==@m').set_index('date')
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
        if omit is not None:use.loc[omit]=0
        change=use.reindex(which,fill_value=0).to_numpy()
        alpha=(change==1).astype(float)*(1. if name=='P' else .5)
        k=ii[used&(alpha>0)]; x=t.copy()
        for id in (a,b):
            x[k,id[k]]+=alpha[k]*(mass[k]/2-x[k,id[k]])
        j=ii[used&(change<0)]
        if len(j):
            assert name=='B' and np.allclose(abs(expected[j]-.5),1/6)
            new_w=np.where(expected[j]>.5,.75,.25)
            x[j,a[j]]=mass[j]*new_w;x[j,b[j]]=mass[j]*(1-new_w)
        assert np.allclose(x[ii,a]+x[ii,b],mass,atol=1.e-10,rtol=0)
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
        res=c.run_native(*variant('S',dt),'base')
        u=res['nav'].loc['2024':];s=c.summary(u)
        omits.append(dict(m=m,date=dt,fav=r.fav,mate=r.mate,days=np.sum((which==dt)&used),**s))
    tapes_out=annotate(P,{k:pd.concat(L,ignore_index=True) for k,L in files.items()})
    for k,L in tapes_out.items():save(L,k+'_'+m+'.csv.gz')
    save(pd.DataFrame(omits,columns="m date fav mate days years start end initial final log cagr maxdd".split()),prefix+f'omit_{m}.csv')
    save(pd.DataFrame(rows),prefix+f'account_{m}.csv')
    save(pd.DataFrame(tapes,columns=['m','arm','source']),prefix+f'identity_{m}.csv')
    save(pd.DataFrame(qc,columns='m arm sc dates fills err_nav_cash err_fill err_weight'.split()),prefix+f'parity_{m}.csv')
if __name__=='__main__':run(sys.argv[1])
