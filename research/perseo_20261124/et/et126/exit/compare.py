"""ET126, isolated local decisions on a common historical trigger set."""
from pathlib import Path
import numpy as np
import pandas as pd
import hashlib,io,zipfile,math

H=Path(__file__).resolve().parent
P=H.parents[1]
def private(k,sha):
    name=f'Perseo_ET{k:02d}_Ricerca.zip'
    path=next(p/name for p in (P/'inputs'/'ETF',P/'inputs') if (p/name).exists())
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    return zipfile.ZipFile(path)
z9=private(9,'f8e0a7855cf444dedc92195708ce07277dc95a2495b587dbddff39eaeb784e4c')
z8=private(8,'47d5b6bb8a825f262bc1fade8b3dcaa7a36ef0b5e4fc4ca50d72ae26916c193f')
z5=private(5,'8d0508add77ff47d2c15d68bc150f8fbe07c10f6ac2509437d8b1c7e64ecd3e4')
def csv(z,name):
    return pd.read_csv(io.BytesIO(z.read(name)),compression='gzip' if name.endswith('.gz') else None,parse_dates=['date'],float_precision='round_trip')
def table(path):
    with np.load(io.BytesIO(z9.read('et09/'+path+'.npz')),allow_pickle=False) as t:return dict(t)

def setup(m):
    q=table('dati/'+m);p=table('results/'+m+'_prob')
    days=pd.DatetimeIndex(q['dates']);tick=list(q['tickers']);bm=tick.index(q['bm'].item())
    daily=pd.DataFrame(q['close'],index=pd.DatetimeIndex(q['calendar']),columns=tick[:-2])
    vol=np.log(daily.where(daily>0)).diff().rolling(63,min_periods=50).std(ddof=1).shift().reindex(days).to_numpy()
    alert=((daily/daily.rolling(63,min_periods=50).max()<=.92)|(daily/daily.shift(5)<=.95)).shift(fill_value=False).loc[days]
    base=np.where(np.isfinite(vol),np.clip(vol*3,.055,.12),.055)
    mo=np.where(alert.to_numpy()[:,bm,None],.055,base)
    thresholds={'UNICA':np.full_like(base,.055),'MarketOff':mo}
    for model in ['R8','R9','F8','F9','Breve8','Breve9']:
        horizon='1' if model.startswith('Breve') else '5'
        ext=p[horizon+'ET0'+model[-1]];simple=p[horizon+'min']
        d=(ext[:,:,0] if model[0]=='F' else simple[:,:,2])-ext[:,:,2]
        thresholds[model]=np.where(d>=.10,.055,mo)
    close=np.where(q['low_observed']&(q['C']>0),q['C'],np.nan)
    ma=pd.DataFrame(close).rolling(5,min_periods=5).mean().to_numpy()
    return days,tick,bm,thresholds,q,close,ma

def entry_offsets(k,j,bm,fill,ref,close,ma,breadth):
    """First admissible day under each ET09 reentry.Controller, single event."""
    deep=fill<=(1-.08)*ref
    def release(first,cap,trend=False):
        for age in range(first,cap):
            day=k+age-1
            if day>=len(close)-1:break
            if close[day,j] > close[day-1,j]:
                if trend and close[day,j]>ma[day,j]:return age
                if not trend and close[day,j]/close[day-2,j]>close[day,bm]/close[day-2,bm] and close[day,j]>=.5*(ref+fill):return age
        return cap
    fast=release(2,4);slow=release(4,7)
    return dict(LOCK1=2,LOCK5=6,FAST=fast,CAUTIOUS=slow,MA5_CAP=release(2,7,True),ADAPT=release(2,7),
                SHOCK_DEPTH=slow if deep else fast,SHOCK=slow if deep or breadth>=.70 else fast)
def sell(q,t,j,threshold):
    opening=q['O'][t,j];low=q['L'][t,j];barrier=q['PC'][t,j]*(1-threshold)
    assert q['observed'][t,j]
    if opening<=barrier or (q['low_observed'][t,j] and 0<low<=barrier):return min(opening,barrier)
    return None
def main():
    stops=csv(z9,'et09/results/stop.csv.gz')
    stops=stops[(stops.scenario=='base')&(~stops.rule.str.startswith('Class'))]
    un=stops[stops.rule=='UNICA'].copy()
    check5=csv(z5,'et05/results/stop.csv').rename(columns={'symbol':'ticker'})
    check8=csv(z8,'et08/results/stop.csv.gz').query("scenario=='base' and rule=='UNICA'")
    keys=['market','date','ticker']
    un=un.merge(check5[keys+['exit','qty','end']],on=keys,validate='1:1')
    un=un.merge(check8[keys+['fill_price']].rename(columns={'fill_price':'price8'}),on=keys,validate='1:1')
    assert len(un)==len(check5)==len(check8)==104
    for a,b in [('exit','fill_price'),('price8','fill_price'),('qty','quantity')]:
        np.testing.assert_allclose(un[a],un[b],atol=1e-8,rtol=0.)
    results=[];audit=[]
    fee=.0015
    for m in ['USA','EU','TR']:
        days,tick,bm,thresholds,q,close,ma=setup(m)
        subset=stops[stops.market==m]
        for x in subset.itertuples():
            k=x.signal_index;j=tick.index(x.ticker)
            assert x.date==days[k]
            np.testing.assert_allclose(x.threshold,thresholds[x.rule][k,j],atol=1e-12,rtol=0)
            price=sell(q,k,j,x.threshold)
            assert price and abs(price-x.fill_price)<1e-9
            assert abs((price*x.quantity*fee+1/10000)-x.fee)<1e-9
        ev=un[un.market==m];nexit=nentry=early=0
        for x in ev.itertuples():
            k=x.signal_index;j=tick.index(x.ticker)
            obs=q['observed'][:,j];op=q['O'][:,j]
            qty=x.quantity*10000
            capital=qty*x.fill_price
            cash=capital*(1-fee)-1
            assert cash>1
            def record(layer,rule,active,pb):
                results.append(dict(layer=layer,market=m,date=x.date,rule=rule,active=active,pb=pb))
            if k+5<len(days) and obs[k+5]:
                nexit+=1
                record('uscita','Mantenere',0,0.)
                for rule,th in thresholds.items():
                    price=sell(q,k,j,th[k,j])
                    gain=(qty*(price*(1-fee)-op[k+5])-1) if price is not None else 0.
                    record('uscita',rule,int(price is not None),gain*1e4/capital)
            events=np.flatnonzero(q['events'][k+1:])+k+1
            end=min(k+21,events[0] if len(events) else len(days))
            assert min(pd.Timestamp(x.end),days[min(k+21,len(days)-1)])==days[min(end,len(days)-1)]
            offsets=entry_offsets(k,j,bm,x.fill_price,q['PC'][k,j],close,ma,q['uneg'][k])
            if end>=len(days) or not obs[end] or not all(obs[k+age] for age in offsets.values() if k+age<end):continue
            nentry+=1
            if end<=k+min(offsets.values()):early+=1
            record('rientro','Cassa',0,0.)
            for rule,age in offsets.items():
                active=k+age<end
                gain=0.
                if active:
                    units=(cash-1)/(op[k+age]*(1+fee))
                    gain=units*op[end]*(1-fee)-1-cash
                record('rientro',rule,int(active),gain*1e4/cash)
        hold=pd.concat([pd.read_csv(x,parse_dates=['date']) for x in sorted((P/'et118/out').glob(f'orders_{m}_*.csv.gz'))])
        d2=hold[(hold.key=='hold_on')&(hold.kind=='STOP')&(hold.date>='2022-01-03')]
        shared=len(ev.merge(d2,on=['date','ticker'],validate='1:1'))
        audit.append(dict(market=m,events=len(ev),days=ev.date.nunique(),exit_valid=nexit,entry_valid=nentry,early=early,
                          threshold_checks=len(subset),d2_stops=len(d2),shared=shared))
    a=pd.DataFrame(results)
    out=[]
    for sample,df in [('all',a),('since24',a[a.date.dt.year>=2024])]:
        for (layer,m,rule),g in df.groupby(['layer','market','rule']):
            v=g.pb.sort_values()
            out.append(dict(sample=sample,layer=layer,market=m,rule=rule,events=len(g),dates=g.date.nunique(),active=g.active.sum(),
                            positive=(v>0).sum(),negative=(v<0).sum(),mean_bp=v.mean(),median_bp=v.median(),
                            worst10_bp=v.iloc[:math.ceil(len(v)*.10)].mean(),omit3_bp=v.iloc[:-3].mean()))
    o=pd.DataFrame(out)
    o['rank']=o.groupby(['layer','market','sample']).mean_bp.rank(ascending=False,method='average')
    o['mean_rank']=o.groupby(['layer','rule','sample'])['rank'].transform('mean')
    o.sort_values(['layer','sample','market','rank','rule']).to_csv(H/'scores.csv',index=False,float_format='%.9g')
    compact=o[o['sample']=='all'].pivot(index=['layer','rule'],columns='market',values='mean_bp').reset_index().rename(columns={'rule':'model'})
    compact['unit']='pb/evento';compact['better']='max'
    compact[['layer','model','USA','EU','TR','unit','better']].to_csv(H/'compact.csv',index=False,float_format='%.12g')
    pd.DataFrame(audit).to_csv(H/'checks.csv',index=False)
    print('Checks passed',audit)
if __name__=='__main__':main()
