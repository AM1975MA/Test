"""ET177 · Percorsi completi, omissioni e singoli allarmi."""
import sys,types
import numpy as np,pandas as pd
from common import rd,D,save,read as data,K
# F29 ha un proprio modulo common. I riferimenti ET177 sono gia importati.
sys.modules.pop('common')
sys.path.insert(0,'et173')
from accounts import c,controls,read,parity,e
ARMS=['UNICA','F7','B','H','S','P','J','D','R']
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

    p=data('decisions').merge(data('extension')[K+['R']],on=K,validate='1:1')
    w=rd('et176/signals.csv',usecols=K+['end','days'])
    v=p[p.m==m].merge(w,on=K,validate='1:1')
    for col in ['date','end','plan']:v[col]=pd.to_datetime(v[col])
    days=pk.days;cal=pk.plans.index;a,b=pk.q['d1'][0],pk.q['d2'][0];ii=np.arange(len(t))
    assert np.array_equal(days[pk.q['events'] & (days>=v.date.min())],cal[cal>=v.date.min()])
    assert np.array_equal(v.end.iloc[:-1],v.date.iloc[1:]) and v.end.iloc[-1]==days[-1]
    assert set(v.plan)==set(cal[(cal>=v.date.min())&(cal<days[-1])])
    assert np.array_equal(pk.plans.loc[v.plan,['a','b']].values,v[['a','b']].values)
    origin=pd.Series(cal,index=cal).reindex(days,method='ffill')
    assert np.array_equal(origin.loc[v.date],v.plan)
    assert np.array_equal(days.get_indexer(v.end)-days.get_indexer(v.date),v.days)
    choices={k:v[v[k]!=0] for k in ARMS[2:]}
    def variant(arm,omit=None,alone=None):
        code=np.zeros(len(days),int);dt=np.full(len(days),'',dtype='U10')
        if arm in ('UNICA','F7'):return *models[arm],code,dt
        pick=choices[arm]
        if alone is not None:pick=pick[pick.date==alone]
        for r in pick.itertuples():
            if omit==r.date:continue
            if arm=='B' and alone is None:active=(days>=r.date)&(days<r.end)
            else:active=(days>=r.date)&(origin==r.plan).to_numpy()&(days<days[-1])
            assert active.any() and not code[active].any()
            code[active]=3 if arm=='B' else getattr(r,arm)
            dt[active]=str(r.date.date())
        x=t.copy()
        for value,slt in [(1,a),(2,b)]:
            k=ii[code==value]
            assert ((a[k]!=b[k])&(slt[k]<x.shape[1]-2)).all()
            weight=t[k,slt[k]]/2
            x[k,slt[k]]-=weight;x[k,-2]+=weight
        assert np.array_equal(x[(code==0)|(code==3)],t[(code==0)|(code==3)])
        assert np.allclose(x.sum(1),1.,atol=1.e-10) and x.min()>=-1.e-10
        return pk,x,code,dt
    def test(arm,omit=None,alone=None):
        mdl,x,code,dt=variant(arm,omit,alone)
        result=replay(mdl,x,'base',code==3)
        return result['nav'],code
    if stage=='alone':
        baseline=ref.query("arm=='UNICA' & scenario=='base'").set_index('date').nav
        paths=[]
        for r in choices['B'].itertuples():
            nav,action=test('B',alone=r.date)
            j=days.get_loc(r.date);k=ii[action!=0][-1]+1;end=days[k]
            assert np.allclose(nav.iloc[:j+1],baseline.iloc[:j+1],rtol=0,atol=1.e-7)
            g=lambda k:float(nav.iloc[k]/baseline.iloc[k]-1)
            paths.append(dict(m=m,date=r.date,plan=r.plan,finish=end,actual_renewal=(end in cal),
               days=k-j,short=r.end,control5=baseline.loc[r.end]/baseline.iloc[j]-1,control_end=baseline.iloc[k]/baseline.iloc[j]-1,
               gain5=g(days.get_loc(r.end)),gain_open=g(k),gain_next=g(min(k+1,len(days)-1)),gain_terminal=g(-1),
               cagr=c.summary(nav.loc['2024':])['cagr']))
        save(paths,'isolate_'+m+'.csv');print('diramazioni',m,len(paths));return
    if stage=='omit':
        rows=[]
        for arm in ARMS[3:]:
            for r in choices[arm].itertuples():
                nav,code=test(arm,omit=r.date)
                rows.append(dict(m=m,arm=arm,date=r.date,plan=r.plan,code=getattr(r,arm),**c.summary(nav.loc['2024':])))
        save(rows,'omit_'+m+'.csv');print('omissioni',m,len(rows));return
    assert stage=='full'
    qc=[];rows=[];u0={}
    files={k:[] for k in ['eseguiti','nav','mesi','riconciliazione']}
    for arm in ARMS:
        model,tape,signal,start=variant(arm)
        dates=choices[arm].date.tolist() if arm in choices else []
        for sc in c.CASES:
            res=replay(model,tape,sc,signal==3)
            lag=c.CASES[sc][1]
            code=np.r_[0,signal[:-1]] if lag else signal.copy()
            dt=np.concatenate([[''],start[:-1]]) if lag else start.copy()
            code[-1]=0;dt[-1]=''
            assert np.array_equal(code==3,res['action'].astype(bool))
            res['action']=code
            f=c.ledger(m,arm,sc,res,h)
            if arm=='UNICA':u0[sc]=f['nav']
            z=f['nav'];j=f['eseguiti'];mes=f['mesi'];q=f['riconciliazione'];base=u0[sc]
            z['origin']=dt;z['before_cut']=res['q']['_before_Q']
            z['active']=(z.before_cut>0)&(((code==1)&(base.A>0))|((code==2)&(base.B>0))|((code==3)&(base.A+base.B>0)))
            if arm=='F7':z['active']=False
            for field in ['origin','active']:j[field]=j.date.map(z.set_index('date')[field])
            mes['decision']=mes.month.isin(pd.DatetimeIndex(dates).strftime('%Y-%m'))
            mes['intervention']=mes.month.isin(days[z.active].strftime('%Y-%m'))
            if dates:q['first_decision']=min(dates)
            if arm in choices:
                diff=(z.nav-base.nav).abs()>1.e-7
                if diff.any():q['first_path_difference']=z.loc[diff,'date'].min()
                assert np.allclose(z.A,base.A*np.where(code==1,.5,1),rtol=0,atol=1.e-10,equal_nan=True)
                assert np.allclose(z.B,base.B*np.where(code==2,.5,1),rtol=0,atol=1.e-10,equal_nan=True)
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
