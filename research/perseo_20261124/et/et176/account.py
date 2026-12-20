"""ET176 C–D. Conti separati e combinati. Pesi attivi e moltiplicatore del rischio."""
import sys,types
import numpy as np,pandas as pd
from freeze import rd,D,save
sys.path.insert(0,'et173')
from accounts import c,controls,read,parity,e
ARMS=['UNICA','F7','A','B','AB']
def schedule(days,dates,lag):
    assert lag in (0,1) and dates.dtype==bool and len(dates)==len(days)
    mask=np.r_[False,dates[:-1]] if lag else dates.copy()
    mask[-1]=False
    return mask
replay=types.FunctionType(e.replay.__code__,dict(e.replay.__globals__,finestre=schedule))
def run(m,stage):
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

    W=rd(D/'signals.csv',parse_dates=['date','known','end','plan']).query('m==@m').set_index('date')
    assert (W.known<W.index).all() and (W.plan<=W.index).all() and (W.index<W.end).all()
    assert W.end.iloc[-1]==days[-1] and np.array_equal(W.end.iloc[:-1],W.index[1:])
    assert (pk.plans.loc[W.plan,['a','b']].to_numpy()==W[['a','b']].to_numpy()).all()
    assert set(W.plan)==set(cal[(cal>=P.index.min())&(cal<days[-1])])
    assert np.array_equal(which.loc[W.index],W.plan)
    dates=W[W.B==1].index
    widx=pd.Series(W.index,index=W.index).reindex(days,method='ffill')
    scheduled=widx.isin(dates).to_numpy();scheduled[-1]=False
    assert scheduled.sum()==W.loc[dates,'days'].sum()
    def variant(arm,omit='',dt=None):
        mask=scheduled.copy() if arm in ('B','AB') else np.zeros(len(days),bool)
        if omit=='B':mask[widx==dt]=False
        change=np.zeros(len(days),int)
        if arm in ('UNICA','F7'):return *models[arm],mask,change
        x=t.copy()
        if arm in ('A','AB'):
            change=P.A.reindex(which,fill_value=0).to_numpy(copy=True)
            change[~used]=0
            if omit=='A':change[which==dt]=0
            k=ii[change!=0]
            transfer=change[k]*.1*mass[k]*np.where(expected[k]>.5,1.,-1.)
            x[k,a[k]]-=transfer;x[k,b[k]]+=transfer
            assert np.allclose(x[ii,a]+x[ii,b],mass,atol=1.e-10,rtol=0)
            assert np.allclose(x.sum(1),1,atol=1.e-10) and np.array_equal(x[:,-2:],t[:,-2:])
            assert x.min()>=-1.e-10 and np.array_equal(x[~used],t[~used])
        return pk,x,mask,change
    if stage=='omit':
        omits=[]
        for arm in ['A','B','AB']:
            for factor in arm:
                choices=P.index[P.A!=0] if factor=='A' else dates
                for dt in choices:
                    model,tape,mask,change=variant(arm,factor,dt)
                    res=replay(model,tape,'base',mask)
                    u=res['nav'].loc['2024':];s=c.summary(u)
                    omits.append(dict(m=m,arm=arm,omit=factor,date=dt,**s))
                print('omissioni',m,arm,factor,len(choices),flush=True)
        save(omits,f'omit_{m}.csv')
        return
    assert stage=='full'
    qc=[];rows=[];u0={}
    files={k:[] for k in ['eseguiti','nav','mesi','riconciliazione']}
    for arm in ARMS:
        model,tape,mask,change=variant(arm)
        decisions=[]
        if arm in ('A','AB'):decisions.extend(P.index[P.A!=0])
        if arm in ('B','AB'):decisions.extend(dates)
        for sc in c.CASES:
            res=replay(model,tape,sc,mask)
            lag=c.CASES[sc][1]
            direction=np.r_[0,change[:-1]] if lag else change.copy()
            direction[-1]=0
            cut=res['action'].astype(bool)
            res['action']=direction+cut.astype(int)*3
            f=c.ledger(m,arm,sc,res,h)
            if arm=='UNICA':u0[sc]=f['nav']
            v=f['nav'];j=f['eseguiti'];mes=f['mesi'];q=f['riconciliazione']
            v['A_direction']=direction;v['B_cut']=cut
            v['before_cut']=res['q']['_before_Q']
            for field in ['A_direction','B_cut']:j[field]=j.date.map(v.set_index('date')[field])
            mes['decision']=mes.month.isin(pd.DatetimeIndex(decisions).strftime('%Y-%m'))
            if decisions:q['first_decision']=min(decisions)
            if arm in ('A','B','AB'):
                diff=(v.nav-u0[sc].nav).abs()>1.e-7
                if diff.any():q['first_path_difference']=v.loc[diff,'date'].min()
                assert np.array_equal((v.A-u0[sc].A).abs()>1.e-10,direction!=0)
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

    for k,L in files.items():save(pd.concat(L,ignore_index=True),k+'_'+m+'.csv.gz')
    save(rows,f'account_{m}.csv')
    save(pd.DataFrame(qc,columns='m arm sc dates fills err_nav_cash err_fill err_weight'.split()),f'parity_{m}.csv')
if __name__=='__main__':run(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'full')
