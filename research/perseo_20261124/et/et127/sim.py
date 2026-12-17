"""Orchestrate archived signals on independent D2 accounts. Run from et/."""
import sys,os,copy,gzip,inspect,tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
for s in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[s]='1'
sys.path[:0]=['et79','et96']
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
out=Path('et127/out')
M=['USA','EU','TR']
def rd(p):return pd.read_csv(p,float_precision='round_trip')
def write(df,p):df.to_csv(out/(p+'.csv'),index=False,float_format='%.14g')
def pack(df,p):
    buf=gzip.compress(df.to_csv(index=False,float_format='%.17g').encode(),mtime=0)
    if len(buf)>255000:
        h=len(df)//2;pack(df.iloc[:h],p+'_a');pack(df.iloc[h:],p+'_b')
    else:(out/(p+'.csv.gz')).write_bytes(buf)
def widen(h,p):
    """Same fill conventions and observed flags as u93.market.prepare. Preserve original IDs."""
    q=h.q.copy();raw=h.raw;new=sorted((set(p.a)|set(p.b))-set(h.names))
    names=h.names[:-2].append(pd.Index(new)).append(h.names[-2:])
    def add(a,x):return np.column_stack([a[:,:-2],x,a[:,-2:]])
    q['tickers']=names.to_numpy()
    cols=pd.Index(raw['names']).get_indexer(new);assert (cols>=0).all()
    def series(k):return pd.DataFrame(raw[k][:,cols],index=pd.DatetimeIndex(raw['dates']))
    a,b,c=map(series,['open','low','close']);prev=c.ffill().shift()
    for k,data in [('O',a.fillna(prev)),('L',b.fillna(prev)),('PC',prev),('C',c.ffill()),('gap',(a/prev-1).fillna(0)),('observed',a.notna()),('low_observed',b.notna())]:
        q[k]=add(q[k],data.loc[h.days].fillna(1).to_numpy())
    for k in ['UH','SA']:q[k]=np.zeros_like(q['O'],dtype=bool)
    for k in ['d1','d2']:q[k]=np.where(q[k]>=len(h.names)-2,q[k]+len(new),q[k])
    t=add(h.tape,np.zeros((len(h.days),len(new))))
    pk=copy.copy(h.pk);pk.q=q
    return pk,t,names
def prepare(h,p,pk,t,names):
    grid={};acts=[]
    log=np.log(pd.DataFrame(h.raw['close'],columns=h.raw['names'],index=pd.DatetimeIndex(h.raw['dates'])).reindex(columns=names[:-2]))
    for r,g in p.groupby('rule'):
        a=copy.copy(pk);q=a.q=pk.q.copy()
        for key in ['d1','d2','weights','risk_mode']:q[key]=q[key].copy()
        sizes={s:t.copy() for s in ['slot','equal','mv']}
        for row in g.itertuples():
            i=h.days.get_loc(row.date);assert q['events'][i]
            end=np.flatnonzero(q['events'][i+1:]);j=i+1+int(end[0]) if len(end) else len(t)
            ix=np.arange(i,j);u,v=names.get_indexer([row.a,row.b]);assert min(u,v)>=0
            x,y=q['d1'][0,i],q['d2'][0,i];w0=t[ix,x];w1=t[ix,y];account=t[ix,:-2].sum(1)
            assert x!=y and np.allclose(account,w0+w1,atol=1.e-12,rtol=0)
            q['d1'][0,ix]=u;q['d2'][0,ix]=v
            sub=log.loc[:h.days[j-1],[row.a,row.b]].tail(len(ix)+66).diff()
            rho=sub.iloc[:,0].rolling(63,min_periods=45).corr(sub.iloc[:,1]).shift().loc[h.days[ix]]
            q['risk_mode'][ix]=rho.lt(.70).astype(int).values
            for s,z in sizes.items():
                z[ix,:-2]=0
                z[ix,u]=w0 if s=='slot' else account*(.5 if s=='equal' else row.mv)
                z[ix,v]=account-z[ix,u]
                assert np.allclose(z[ix].sum(1),t[ix].sum(1),atol=1.e-12,rtol=0) and z[ix].min()>-1e-12
            acts.append(dict(rule=r,date=row.date,days=len(ix),uni_a=names[x],uni_b=names[y],a=row.a,b=row.b,
                 target=account[0],slot_a=w0[0],mv_a=account[0]*row.mv,observed=bool(q['observed'][i,[u,v]].all()),fallback=row.fallback))
        for s,z in sizes.items():grid[r+'_'+s]=a,z
    return grid,pd.DataFrame(acts)
class Switch:
    def __init__(self,days,module,flag):
        self.days=days;self.flag=flag;self.module=module
    def step(self,k,*state):
        self.active=self.days[k].year>=2022
        if self.active and self.flag=='lock':
            obj=state[-1];obj.rule='LOCK1';obj.config=self.module.RULES['LOCK1']
class Clock:
    def __init__(self,observer):self.o=observer
    def __bool__(self):return self.o.flag!='off' or not self.o.active
def check(ctrl,v):
    assert ctrl['nav'].index.equals(v['nav'].index)
    delta=abs(ctrl['nav']-v['nav']).max();assert delta<1e-7,delta
    pd.testing.assert_frame_equal(ctrl['fills'].reset_index(drop=True),v['fills'].reset_index(drop=True),atol=1.e-7,rtol=0.)
    return delta
def stats(v,beg):
    val=v.loc[beg:];dd=val/val.cummax()-1;days=dd.lt(-1e-12);growth=np.log(val.iloc[-1]/val.iloc[0]);y=(val.index[-1]-val.index[0]).days/365.2425
    return dict(initial=val.iloc[0],final=val.iloc[-1],cagr=np.expm1(growth/y)*100,dd=dd.min()*100,under=int(days.groupby((~days).cumsum()).sum().max()),vol=val.pct_change().std()*np.sqrt(252)*100)
def run(m):
    import engine96 as e
    c=e.c;module=c.engines()[0];source=inspect.getsource(c.run_native);assert source.count('fast_stop=True')==1
    env=dict(c.run_native.__globals__,Clock=Clock)
    exec(compile(source.replace('fast_stop=True','fast_stop=Clock(observer)'),'<ET127>','exec'),env)
    sim=env['run_native']
    p=rd(out/'plans.csv').query('market==@m')
    ref=rd('et118/out/nav_'+m+'.csv.gz')
    fills=pd.concat([rd(k) for k in sorted(Path('et118/out').glob('orders_'+m+'*.gz'))])
    fills.date=pd.to_datetime(fills.date)
    rows=[];months=[];trades=[];series=[];audit=[];opening=[]
    with e.data(m) as h:
        pk,t,names=widen(h,p);grid,plans=prepare(h,p,pk,t,names);grid['UNICA']=(pk,t)
        write(plans,'targets_'+m)
        print(m,len(names),len(h.names),'plan ok',flush=True)
        for sc in c.CASES:
            base=c.run_native(h.pk,h.tape,sc)
            wide=c.run_native(pk,t,sc)
            err=check(base,wide)
            audit.append(dict(scenario=sc,key='expanded',error=err,n=len(wide['fills'])))
            for key,(a,z) in grid.items():
                if sc!='base' and key not in ('PO_mv','VO_mv','PP_mv','OO_mv','UNICA'):continue
                for flag in (['on','off']+(['lock'] if key=='PO_mv' else []) if sc=='base' else ['on']):
                    code=key+'_'+flag+'_'+sc
                    obj=sim(a,z,sc,Switch(h.days,module,flag))
                    v=obj['nav'];o=obj['fills'];idx=v.index>=c.START
                    pd.testing.assert_series_equal(v.loc[:v[idx].index[0]],base['nav'].loc[:v[idx].index[0]],atol=1e-7,rtol=0.)
                    if key=='UNICA' and sc=='base':
                        r='hold_'+flag
                        prior=dict(nav=pd.Series(ref[r].values,index=pd.DatetimeIndex(ref.date)),fills=fills.loc[fills.key==r,c.FILLS])
                        assert prior['nav'].index.equals(v.index)
                        audit.append(dict(scenario=sc,key=code,error=check(prior,obj),n=len(o)))
                    if key=='UNICA' and flag=='on':check(base,obj)
                    q=obj['q'];n=len(v);days=v.index.get_indexer(o.date);tick=names.get_indexer(o.ticker)
                    assert min(days)>=0 and min(tick)>=0
                    flow=np.zeros_like(q['O']);np.add.at(flow,(days,tick),(o.notional/o.price).values)
                    qty=flow.cumsum(0);fees=np.bincount(days,weights=o.fee,minlength=n)
                    cash=10000-np.bincount(days,weights=(o.fee+o.notional),minlength=n).cumsum()
                    bal=np.r_[10000,cash[:-1]+(qty[:-1]*q['O'][1:]).sum(1)];er=max(abs(bal-v.values))
                    assert er<1e-7 and cash.min()>-1e-7 and qty.min()>-1e-7
                    assert (qty>1e-7).sum(1).max()<=2 and not (days==n-1).any()
                    a1=o[o.date>=c.START];stops=int(a1.kind.eq('STOP').sum())
                    if flag=='off':assert stops==0
                    book=obj['book']['ledger'];exposure=((qty*q['O']).sum(1)/v.values)[idx]
                    assert max(exposure)<1.001
                    years=(v.index[-1]-v[idx].index[0]).days/365.2425
                    k1=v[idx].groupby(v[idx].index.to_period('M')).first();ii=v.index.get_indexer(k1.index.to_timestamp().map(lambda dt:v.index[v.index.searchsorted(dt)]))
                    assert len(ii)==59 and np.allclose(k1.values,v.iloc[ii].values)
                    logs=np.diff(np.log(k1.values));cum=np.r_[0,fees.cumsum()]
                    for j,ret in enumerate(logs):
                        x,y=ii[j:j+2];fee=(cum[y]-cum[x])/v.iat[x]
                        months.append(dict(key=code,month=str(k1.index[j]),log=ret,net=np.expm1(ret),fee=fee,gross_fixed=np.expm1(ret)+fee))
                    rows.append(dict(key=code,orders=len(a1),stops=stops,fees=a1.fee.sum(),annual_turnover=(abs(a1.notional.values)/v.loc[a1.date].values).sum()/years,
                        invested=100*exposure.mean(),blocked=book[idx,11].sum(),stale=book[idx,20].sum(),error=er,
                        cagr24=stats(v,'2024')['cagr'],**stats(v,c.START)))
                    if sc=='base':
                        rebal=o.kind.eq('REBALANCE').values
                        np.add.at(qty,(days[~rebal],tick[~rebal]),-(o.notional/o.price).values[~rebal])
                        for i in sorted(set(h.days.get_loc(dt) for dt in p.date.unique())):
                            target=z[i,:-2];live=qty[i,:-2]*q['O'][i,:-2]/v.iat[i]
                            opening.append([code,str(h.days[i].date()),int((target>1.e-8).sum()),int(((target>1.e-8)&(live>1.e-8)).sum()),live.sum(),book[i,11]])
                    trades.append(o.assign(key=code));series.append(v.rename(code))
                    if len(rows)%15==0:print(m,code,len(rows),flush=True)
        assert len(rows)==72
        pack(pd.concat(series,axis=1).rename_axis('date').reset_index(),'nav_'+m)
        pack(pd.concat(trades,ignore_index=True),'orders_'+m)
        pack(pd.DataFrame(opening,columns=['key','date','requested','held','invested','blocked']),'opening_'+m)
        write(pd.DataFrame(audit),'checks_'+m);write(pd.DataFrame(rows),'accounts_'+m)
        write(pd.DataFrame(months),'months_'+m);print(m,'finished',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as work:
        os.environ['ET79_Q']=work
        import core79
        core79.restore()
        with ProcessPoolExecutor(3) as pool:list(pool.map(run,M))
