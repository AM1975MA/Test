"""Upper-layer policies sharing an immutable pair and the native controller."""
import numpy as np
import pandas as pd
from market import BM

METHODS=('CONTROLLO','RISCHIO','FORZA','TREND','VOL','RIENTRO','COMBINATO')


def build_tapes(m):
    q=m.q
    cash=len(q['tickers'])-2
    days=m.days
    allclose=m.close
    changes=allclose.pct_change(fill_method=None)
    logr=np.log(allclose).diff()
    rets={h:allclose.pct_change(h,fill_method=None).shift().reindex(days).to_numpy() for h in (21,63,126)}
    means=allclose.rolling(63,min_periods=50).mean().shift().reindex(days).to_numpy()
    last=allclose.shift().reindex(days).to_numpy()
    vol=logr.rolling(63,min_periods=50).std().shift().reindex(days).to_numpy()
    pos=allclose.index.get_indexer(days)
    firstweek=~days.to_period('W-FRI').duplicated()
    event=q['events']
    params=[]; audit=[]
    wa=wr=wf=.5; half_pair=False
    half_legs=set(); prior=set()
    for k,day in enumerate(days):
        a,b=q['d1'][0,k],q['d2'][0,k]
        if a==cash:
            half_legs=set(); prior=set(); half_pair=False
            params.append((.5,.5,.5,False,False,False))
            continue
        if event[k]:
            row=m.plans.loc[day]
            wa=float(row.quota_a_se_coppia) if np.isfinite(row.quota_a_se_coppia) else .5
            wf=wa;wr=wa
            vv=vol[k,[a,b]]
            if np.isfinite(vv).all() and (vv>1e-10).all():
                x=wa/vv[0];y=(1-wa)/vv[1]
                wr=float(np.clip(x/(x+y),1/3,2/3))
            if prior!={a,b}:
                half_pair=False
            half_legs &= {a,b}
        if firstweek[k] or event[k]:
            if firstweek[k] and not event[k]:
                fast,slow=(v[k,a]-v[k,b] for v in (rets[21],rets[63]))
                if fast*slow>0:
                    wf=2/3 if fast>0 else 1/3
            for j in (a,b):
                if rets[63][k,j]<0 and rets[126][k,j]<0:
                    half_legs.add(j)
                elif rets[21][k,j]>0 and last[k,j]>means[k,j]:
                    half_legs.discard(j)
            ix=pos[k]
            hist=changes.iloc[max(0,ix-126):ix,[a,b]].to_numpy()
            port=hist@np.array([wa,1-wa])
            long=port[np.isfinite(port)]
            short=port[-21:];short=short[np.isfinite(short)]
            vr=np.nan
            r21=rets[21][k,[a,b]]@np.array([wa,1-wa])
            if len(short)>=17 and len(long)>=100 and np.std(long,ddof=1)>1e-8:
                vr=np.std(short,ddof=1)/np.std(long,ddof=1)
                if vr>1.5 and r21<0:
                    half_pair=True
                elif vr<1.1 or r21>0:
                    half_pair=False
            audit.append(dict(market=m.name,date=day,known=allclose.index[ix-1],a=q['tickers'][a],b=q['tickers'][b],
                              base_a=wa,risk_a=wr,weekly_a=wf,half_a=a in half_legs,half_b=b in half_legs,half_port=half_pair,
                              vol_ratio=vr,r21=r21))
        params.append((wa,wr,wf,a in half_legs,b in half_legs,half_pair))
        prior={a,b}
    tapes={}
    for method in METHODS:
        target=m.unmodified.copy()
        for k,(w,w_risk,w_week,half_a,half_b,half_port) in enumerate(params):
            a,b=q['d1'][0,k],q['d2'][0,k]
            if a==cash:
                continue
            weight=w_risk if method in ('RISCHIO','COMBINATO') else (w_week if method=='FORZA' else w)
            mass=target[k,a]+target[k,b]
            if min(target[k,a],target[k,b])>1e-10:
                target[k,a]=weight*mass
                target[k,b]=(1-weight)*mass
            if method in ('TREND','COMBINATO'):
                for j,half in [(a,half_a),(b,half_b)]:
                    if half:
                        delta=.5*target[k,j]
                        target[k,j]-=delta; target[k,cash]+=delta
            if method=='VOL' and half_port:
                target[k,[a,b]]*=.5
                target[k,cash]+=.5*mass
        assert np.allclose(target.sum(axis=1),1) and target.min()>=-1e-12
        tapes[method]=target
    return tapes,pd.DataFrame(audit)


def new_controller(module,m,q,staged,delay):
    inputs=module.Inputs(q,BM[m.name])
    if not staged:
        obj=module.Controller('SHOCK_DEPTH',inputs,delay)
        obj.half_days=0
        return obj

    class Staged(module.Controller):
        def __init__(self):
            super().__init__('SHOCK_DEPTH',inputs,delay)
            self.until=np.full(inputs.size,-1)
            self.ma21=pd.DataFrame(inputs.close).rolling(21,min_periods=18).mean().to_numpy()
            self.half_days=0

        def stop(self,day,ticker,raw_fill,reference,mode):
            self.until[ticker]=-1
            return super().stop(day,ticker,raw_fill,reference,mode)

        def availability(self,day,locked):
            waiting=~self.release.copy()
            cap=super().availability(day,locked)
            j=day-1-self.lag
            if j<2:
                return cap
            now=np.flatnonzero(waiting & self.release)
            if len(now):
                deep=self.raw_stop[now]<=(1-self.depth_loss)*self.ref[now]
                deadline=np.where(deep,7,4)
                expired=day-self.stop_day[now]>=deadline
                weak=self.x.close[j,now]<self.ma21[j,now]
                activate=now[expired & weak & ~self.confirm(now,j)]
                self.until[activate]=day+5
            pending=np.flatnonzero(self.until>=0)
            done=(day>=self.until[pending])|(self.x.close[j,pending]>=self.ma21[j,pending])
            self.until[pending[done]]=-1
            partial=pending[~done]
            cap[partial]=np.minimum(cap[partial],.5)
            self.half_days+=len(partial)
            return cap

    return Staged()
