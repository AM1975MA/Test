import sys
sys.path.insert(0,'et127')
from sim import *
import engine96 as e
Z=Path('et153');H=[5,10,21,42,63]
def write(f,n):f.to_csv(Z/(n+'.csv'),index=False,float_format='%.15g')
def events(h):
    p=rd('et127/out/plans.csv').query("rule=='OO'")
    plans=set(p[p.market==h.m].date)
    ix=np.flatnonzero(h.q['events']&(h.days.year>=2022)&(h.days<h.days[-1]))
    assert len(plans)==58 and plans<=set(h.days[ix].strftime('%Y-%m-%d'))
    return ix,plans
def book(h,z):
    obj=e.c.run_native(h.pk,z,'base');v=obj['nav'];o=obj['fills']
    q=obj['q'];di=h.days.get_indexer(o.date);tj=h.names.get_indexer(o.ticker)
    assert min(di)>=0 and min(tj)>=0
    flow=np.zeros_like(q['O']);stop=np.zeros_like(flow);paid=np.zeros_like(flow)
    np.add.at(flow,(di,tj),(o.notional/o.price).values)
    np.add.at(stop,(di,tj),np.where(o.kind=='STOP',o.notional/o.price,0))
    np.add.at(paid,(di,tj),(o.fee+o.notional).values)
    qty=flow.cumsum(0);cash=10000-paid.sum(1).cumsum()
    bal=np.r_[10000,cash[:-1]+(qty[:-1]*q['O'][1:]).sum(1)]
    err=np.max(abs(bal-v.values))
    assert err<1e-7 and qty.min()>-1e-7 and cash.min()>-1e-7
    value=np.vstack([np.zeros(len(h.names)),qty[:-1]*q['O'][1:]])
    pnl=np.diff(value,axis=0)-paid[:-1]
    assert np.max(abs(pnl.sum(1)-np.diff(v)))<1e-7
    exposure=(qty-stop)*q['O']/v.values[:,None]
    return v,o,pnl,exposure,err
def histories(m):
    with e.data(m) as h:
        ix,plans=events(h);v,o,pnl,ex,err=book(h,h.tape)
        ref=rd('et152/nav_'+m+'.csv');assert np.max(abs(v.loc['2024':].values-ref.UNICA.values))<1e-7
        r=h.raw;ds=pd.DatetimeIndex(r['dates']);tick=pd.Index(r['names'])
        d=np.load('et148/'+m+'_daily.npz');a,b=np.nonzero(d['valid']&(d['fam']>=0))
        s=np.load('et151/'+m+'_scores.npy')
        grid=np.full_like(d['mask'],-1,int);grid[a,b]=np.arange(len(a))
        dates=pd.Index(d['day']);names=pd.Index(d['tick'])
        result=[];rec=[]
        for i,j in zip(ix,np.r_[ix[1:],len(v)-1]):
            date=str(h.days[i].date());end=str(h.days[j].date());t=ds.get_loc(date);prior=str(ds[t-1].date())
            gains=pnl[i:j].sum(0)/v.iloc[i];sel=np.flatnonzero(h.tape[i,:-2]>1e-9)
            assert abs(gains.sum()-(v.iloc[j]/v.iloc[i]-1))<1e-9
            rec.append([m,date,end,date in plans,len(sel),gains.sum(),gains[sel].sum(),gains.sum()-gains[sel].sum()])
            for k in sel:
                name=h.names[k];u=tick.get_loc(name);c=r['close'][:,u];op=r['open'][t,u]
                p=c[t-64:t].astype(float);p[p<=0]=np.nan
                hist=np.diff(np.log(p))
                code=grid[dates.get_loc(prior),names.get_loc(name)] if prior in dates and name in names else -1
                row=dict(m=m,date=date,end=end,plan=date in plans,ticker=name,weight=h.tape[i,k],held=ex[i,k],contribution=gains[k],loss=int(gains[k]<=-.01),prior=prior,
                         vol=np.nanstd(hist),r5=p[-1]/p[-6]-1,r21=p[-1]/p[-22]-1,r63=p[-1]/p[-64]-1,draw=p[-1]/np.nanmax(p)-1,
                         mag=s[code,0] if code>=0 else np.nan,up=s[code,4] if code>=0 else np.nan,absent=int(code<0))
                for n in H:
                    last=t+n-1;ok=last<len(c) and op>0 and (r['volume'][t:last+1,u]>0).all() and (c[t:last+1]>0).all()
                    row['g'+str(n)]=c[last]/op-1 if ok else np.nan
                    row['end'+str(n)]=str(ds[last].date()) if ok else ''
                result.append(row)
        print(m,len(rec),len(result),flush=True)
        return result,rec
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(histories,M))
    write(pd.DataFrame(sum([x[0] for x in r],[])),'history')
    write(pd.DataFrame(sum([x[1] for x in r],[]),columns='m date end plan n account selected residual'.split()),'events')
