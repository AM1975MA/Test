"""Simultaneous circular-block intervals. Positive signed gains always favor the variant."""
from pathlib import Path
import numpy as np
import pandas as pd
O=Path('et130/out')
def read(x):
    return pd.read_csv(O/(x+'.csv'),float_precision='round_trip')
def write(df,p):
    df.to_csv(O/(p+'.csv'),index=False,float_format='%.12g')
mkt=['USA','EU','TR']
K=['layer','market']
mods=pd.concat([read(p) for p in ['dati','modelli','costi','rischio','uscite']])
assert not mods.duplicated(K+['month']).any()
assert set(mods.layer)=={'L%02d'%i for i in range(1,16)}|{'F7'}
assert np.isfinite(mods[['new','ref','simple']]).all().all()
mods=mods.sort_values(K+['month'])
def measure(d):
    sign=np.where(d.layer.isin(['L07','L08','L13','L14']),1,-1)
    d=d.copy()
    d['gain']=sign*(d.new-d.ref)
    d['over_simple']=sign*(d.new-d.simple)
    eps=np.where(d.layer.isin(['L10','L12','L15']),1.e-5,1.e-12)
    d['distinct']=d.gain.abs()>eps
    d['better']=d.gain>eps
    return d
mods=measure(mods)
def aggregate(df):
    return df.groupby(K,as_index=False).agg(months=('month','size'),n=('n','sum'),first=('month','min'),last=('month','max'),ref=('ref','mean'),new=('new','mean'),simple=('simple','mean'),gain=('gain','mean'),vs_simple=('over_simple','mean'),omit3=('gain',lambda s:s.nsmallest(len(s)-3).mean() if len(s)>3 else np.nan),changed_score=('distinct','sum'),better=('better','sum'))
tab=aggregate(mods)
sync=mods[mods.groupby(['layer','month']).market.transform('size')==3]
write(aggregate(sync),'comuni')
# Same uniform block-start percentiles for simultaneous panel resampling.
# Different calendars do not align perfectly. Add a calendar-time check with missing cells preserved.
def bands(length,calendar=False):
    rng=np.random.default_rng(130)
    B=12000
    mat=mods.pivot(index='month',columns=K,values='gain')
    mat=mat.loc[:,[k for k in mat if mat[k].count()>=24 and mat[k].std()>1e-12 and k[0]!='F7']]
    uniform=rng.uniform(size=(B,(len(mat)+length-1)//length))
    def indices(n):
        pos=np.floor(uniform[:,:(n+length-1)//length]*n).astype(int)
        return ((pos[:,:,None]+np.arange(length))%n).reshape(B,-1)[:,:n]
    samples=[]
    for k in mat:
        x=mat[k].to_numpy()
        if not calendar:x=x[np.isfinite(x)]
        v=x[indices(len(x))]
        count=np.isfinite(v).sum(1)
        samples.append(v.sum(1)/len(x) if not calendar else np.nansum(v,1)/np.where(count>0,count,np.nan))
    draws=np.array(samples).T
    draws=draws[np.isfinite(draws).all(1)]
    center=mat.mean().to_numpy()
    std=draws.std(axis=0,ddof=1)
    # Degenerate block means do not support inference.
    assert std.min()>1e-16 and len(draws)>10000
    critical=np.quantile(abs((draws-center)/std).max(1),.95)
    return pd.DataFrame([dict(layer=k[0],market=k[1],block=length,calendar=calendar,B=len(draws),family=len(center),
                              critical=critical,se=s,lower=x-critical*s,upper=x+critical*s)
                         for k,s,x in zip(mat.columns,std,center)])
all_bands=pd.concat([bands(length,cal) for length in (3,6,12) for cal in (False,True)])
write(all_bands,'bande')
t=all_bands[~all_bands.calendar]
tab=tab.merge(t[t.block==6][K+['lower','upper']],on=K,how='left')
tab['all3']=tab.set_index(K).index.isin(t.groupby(K).lower.min().loc[lambda z:z>0].index)
tab['market']=pd.Categorical(tab.market,mkt,ordered=True)
tab=tab.sort_values(K)
write(tab,'sintesi')
print(tab[['layer','market','months','ref','new','gain','omit3','lower','upper','all3']].to_string(index=False,float_format=lambda x:'%.5g'%x))
a=read('diagnosi').groupby(['item','market']).agg({'n':['size','sum'],'ref':'mean','new':'mean','simple':'mean'})
print(a.to_string())
print(read('incroci').groupby(['task','market']).agg({'base':'mean','new':'mean','adapt':'mean','both':'mean','interaction':'mean','changed':'sum','changed_adapt':'sum'}).to_string())
