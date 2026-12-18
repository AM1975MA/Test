"""Construct order targets using only prior data and the ET99 forecasts."""
import sys
sys.path.insert(0,'et128')
import run128 as lib
from lock128 import *
out=Path('et129/out');out.mkdir(exist_ok=True)
prior.out=out
write=prior.write
def build(h):
    m=h.m;p=rd('et127/out/plans.csv').query('market==@m')
    pk,t,names=prior.widen(h,p)
    dist,missing,lock=prepare(h,names)
    assert lock==[s for s in Path('et128/out/frozen.txt').read_text().splitlines() if s.startswith(m+' ')]
    dist['fixed']=np.full_like(dist['vol'],.055)
    grid,_=prior.prepare(h,p,pk,t,names);grid['UNICA']=(pk,t)
    held=rd('et99/out/held.csv').query('market==@m').set_index(['date','ticker'])
    assert held.index.is_unique
    idx=pd.DatetimeIndex(h.raw['dates']);cols=pd.Index(h.raw['names'])
    rows=[];lines=[];plans={}
    for plan in lib.MAIN:
        a,z=grid[plan]
        keys=['base','pesi','cassa','insieme']+(['tilt','cap'] if plan=='UNICA' else [])
        tapes={s:z.copy() for s in keys}
        for dt in sorted(p.date.unique()):
            k=h.days.get_loc(dt);ends=np.flatnonzero(a.q['events'][k+1:])
            end=k+1+int(ends[0]) if len(ends) else len(h.days)
            u=[a.q[x][0,k] for x in ('d1','d2')]
            assert max(u)<len(names)-2 and len(set(u))==2
            n1,n2=names[u];ix=idx.get_loc(dt);jj=cols.get_indexer([n1,n2])
            assert min(jj)>=0 and ix>=64
            r=np.diff(np.log(h.raw['close'][ix-64:ix,jj]),axis=0)
            r=r[np.isfinite(r).all(1)]
            sd=np.std(r[:,0]-r[:,1],ddof=1)*np.sqrt(21) if len(r)>=50 else np.nan
            w=z[k,u];tot=w.sum();d=dist['vol'][k,u];target=.055*tot
            b=w*(.055/d);f=b.sum()/tot if tot else 1.
            xx={'base':w,'pesi':b/f,'cassa':w*f,'insieme':b}
            pred=np.nan
            if plan=='UNICA':
                if all((dt,x) in held.index for x in [n1,n2]):
                    g=held.loc[[(dt,n1),(dt,n2)]]
                    if g.ok.all() and np.isfinite(g.cal_mean).all():
                        assert all((g[t].dropna()<dt).all() for t in ['last_price','latest_train','latest_plan'])
                        pred=g.cal_mean.iloc[0]-g.cal_mean.iloc[1]
                adj=0.
                if np.isfinite(pred) and sd>0 and min(b)>0:
                    adj=np.clip(.1*b.sum()*np.clip(pred/sd,-1,1),-b[0],b[1])
                y=b+np.array([adj,-adj]);xx['tilt']=y
                xx['cap']=y*min(1.,target/(y@d)) if y@d>0 else y
            assert abs(b@d-target)<1e-10
            # Apply the same frozen coefficients to each native allocation, including temporary reductions.
            for l in range(k,end):
                orig=z[l,u];am=orig.sum()
                assert abs(z[l,:-2].sum()-am)<1e-12
                if am==0:continue
                both=orig*(.055/d);factor=both.sum()/am
                dyn=dict(pesi=both/factor,cassa=orig*factor,insieme=both)
                if plan=='UNICA':
                    shift=0. if min(both)==0 or not b.sum() else np.clip(adj/b.sum()*both.sum(),-both[0],both[1])
                    yy=both+np.array([shift,-shift]);dyn['tilt']=yy
                    dyn['cap']=yy*min(1.,.055*am/(yy@d))
                for s,weight in dyn.items():
                    assert np.all(weight[orig==0]==0) and weight.sum()<=am+1.e-12
                    if l==k:assert np.allclose(weight,xx[s],atol=1.e-12,rtol=0.)
                    if not np.allclose(weight,orig,atol=1.e-14,rtol=0):
                        tapes[s][l,u]=weight
                        tapes[s][l,-2]+=max(0.,am-weight.sum())
            for s,y in xx.items():
                assert min(y)>=0 and y.sum()<=tot+1e-12
                rows.append(dict(market=m,plan=plan,date=dt,size=s,days=end-k,last=idx[ix-1].date(),a=n1,b=n2,
                    w1=w[0],w2=w[1],d1=d[0],d2=d[1],a1=y[0],a2=y[1],amount=y.sum(),budget=target,
                    risk=y@d,fixed=.055*y.sum(),error=y@d-target,hhi=(y@y)/y.sum()**2 if y.sum() else np.nan,
                    predicted_vol=np.std(r@y,ddof=1)*np.sqrt(252) if len(r)>=50 else np.nan,
                    common=len(r),sigma=sd,pred=pred,fallback=int(missing['vol'][k,u].sum())))
        for s,zz in tapes.items():
            assert np.allclose(zz.sum(1),z.sum(1),atol=1.e-12,rtol=0) and zz.min()>-1.e-12
            lines.append(' '.join([m,plan,s,digest(zz)]))
        plans[plan]=(a,z,tapes)
    assert len(rows)==580
    return plans,names,dist,lines,pd.DataFrame(rows)
def lock(m):
    import engine96 as e
    with e.data(m) as h:
        _,_,_,lines,g=build(h)
        prior.pack(g,'plans_'+m)
        print(m,g.groupby('size').amount.mean(),g['common'].min(),g.pred.count(),flush=True)
        return lines
if __name__=='__main__':(out/'frozen.txt').write_text('\n'.join(sum(launch(lock),[]))+'\n')
