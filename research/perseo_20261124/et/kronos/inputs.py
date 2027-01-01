"""X6 point-in-time signals, local calendars, no outcomes for model inputs."""
import pandas as pd,numpy as np,zipfile,os
from pathlib import Path
src=Path(os.environ.get("FONTE","/tmp/tc_data/fonte"))
archive=os.environ.get("X6","/mnt/data/Perseo_X6.zip")
areas=['TR','USA','EU']
hs=[1,2,5,21]
def bars(m):
    if m=='TR':
        with np.load(src/'conto_TR/assi.npz') as a: days,names=a['dates'],a['names']
        with np.load(src/'conto_TR/barre.npz') as a:
            o,l,h,c,v,d,s,u=np.moveaxis(a['raw'],2,0)
            o=np.where(u==1,o,np.nan); c=np.where(u==1,c,np.nan)
            d=np.nan_to_num(d);assert np.all(~np.isfinite(s)|(s==1))
    else:
        with np.load(src/f'Perseo_F29/frozen/corrette/{m}.npz') as a:
            days,names=a['dates'],a['names']
            o,h,l,c,v=[a[k] for k in ['open','high','low','close','volume']]
            d=np.zeros_like(c)
    # Mirror the X6 OHLC consistency rules on the labels and on the past.
    valid=(o>0)&(c>0)&(h>=l)&(l>0)&np.isfinite(o+c+h+l)
    bad=valid&((o>h*1.00001)|(o<l*.99999)|(c>h*1.00001)|(c<l*.99999))
    ok=~(bad&(v>0)&np.isfinite(v)) if m=='TR' else valid&~bad
    o=np.where(ok&(o>0),o,np.nan);c=np.where(ok&(c>0),c,np.nan)
    end=np.searchsorted(days,np.datetime64("2026-11-02"),side='right')
    days=pd.DatetimeIndex(days[:end])
    assert days.is_monotonic_increasing and days.is_unique and days[-1]==pd.Timestamp('2026-11-02')
    return days,names,*[a[:end] for a in (o,h,l,c,v,d)]
def x6(m,h=5,columns=None):
    with zipfile.ZipFile(archive) as z:
        return pd.read_parquet(z.open(f'privati6/{m}_{h}.parquet'),columns=columns)
def prep():
    rows=[];xx=[];rr=[];ss=[];aud=[]
    for m in areas:
        days,names,o,h,l,c,v,d=bars(m)
        a=x6(m,5,['data','j','adv','valido','anno','continuita','comune'])
        a=a[a.valido & (a.adv>=1e6)].dropna(subset=['anno','continuita'])
        assert not a.duplicated(['data','j']).any()
        groups=dict(tuple(a.groupby('data')))
        times=np.array([np.zeros(len(days)),np.zeros(len(days)),days.weekday,days.day,days.month],np.float32).T
        for t in range(days.searchsorted('2024-06-01'),len(days)-2,5):
            dt=days[t]
            if dt not in groups: 
                aud.append([m,dt,0,0,0]);continue
            u=groups[dt].sort_values(['adv','j'],ascending=[False,True])
            j=u.j.values.astype(int)
            win=slice(t-63,t+1)
            raw=np.stack([z[win,j].T for z in (o,h,l,c,v)],-1)
            O,H,L,C,V=raw.transpose(2,0,1)
            ok=(np.isfinite(raw)&(raw>0)).all((1,2))&((H*1.00001>=np.maximum(O,C))&(L*.99999<=np.minimum(O,C))&(H>=L)).all(1)
            ret=(C+d[win,j].T)/c[t-64:t,j].T-1
            ok &= (np.isfinite(ret)&(ret>-1)).all(1)
            pos=np.flatnonzero(ok)[:20]
            aud.append([m,dt,len(j),ok.sum(),len(pos) if len(pos)>=10 else 0])
            if len(pos)<10:continue
            b=u.iloc[pos].copy()
            np.testing.assert_allclose((C[pos,-21:]*V[pos,-21:]).mean(1),b.adv,rtol=1e-8)
            b['vol21']=ret[pos,-21:].std(1,ddof=1)
            b['area']=m;b['ticker']=names[j[pos]];b['t']=t
            rows.append(b)
            xx.append(np.concatenate([raw[pos],(V[pos]*raw[pos,:,:4].mean(2))[...,None]],axis=-1))
            rr.append(ret[pos])
            # Only known dates are used for still-unmatured horizons. Padding is never scored.
            stamp=times[t-63:t+23]
            stamp=np.pad(stamp,((0,86-len(stamp)),(0,0)),mode='edge')
            ss.append(np.repeat(stamp[None],len(pos),axis=0))
    df=pd.concat(rows,ignore_index=True)
    df.to_parquet("private/index.parquet")
    np.savez('private/features.npz',x=np.concatenate(xx).astype('f'),r=np.concatenate(rr).astype('f'),stamp=np.concatenate(ss))
    pd.DataFrame(aud,columns=['area','data','disponibili','validi','scelti']).to_csv('out/copertura.csv',index=False)
    print(df.groupby('area').agg({'data':['min','max','nunique','size'],'ticker':'nunique','adv':'min'}))
if __name__=='__main__': prep()
