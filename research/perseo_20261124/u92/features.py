"""Form causal weekly training origins and monthly investable cross sections."""
import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from bars import HERE, PROJECT, MARKETS, metadata
sys.path.insert(0,str(PROJECT/'u46'))
from universe import cluster_sample

BASE = ['ret_5','ret_21','ret_63','ret_126','vol_21','vol_63','dd_21','mom_risk']
BLOCKS = {
    'accelerazione':['mom_21_5','mom_63_5','acc_5_21','acc_21_63','jerk'],
    'traiettoria':['eff_63','slope_21','slope_63','boll_z20','rsi14','autocorr1_21','dominant_energy64'],
    'rischio':['vol_10','vol_126','downvol_21','downvol_63','energy_21','energy_63','directional_energy_63'],
    'seduta':['intraday_mean5','atr_14','atr_ratio'],
    'volumi':['volume_ratio5_20','volume_ratio20_63'],
    'cluster':['cluster_acc_5_21_mean','cluster_eff_63_mean','cluster_ret_21_mean','cluster_breadth63',
               'ret_21_vs_cluster','ret_21_cluster','eff_63_cluster','eff_63_vs_cluster','vol_63_vs_cluster']
}
ALL = BASE + sum(BLOCKS.values(),[])


def features(c,o,h,l,v):
    # Every array ends at the close preceding the decision.
    log = np.log(c)
    lr = np.diff(log,axis=0)
    z = {}
    for w in [3,5,10,21,63,126]:
        z[f'ret_{w}'] = c[-1]/c[-1-w]-1
    for w in [10,21,63,126]:
        z[f'vol_{w}'] = lr[-w:].std(axis=0,ddof=1)*np.sqrt(252)
    for w in [21,63]:
        r = lr[-w:]
        z[f'downvol_{w}'] = np.sqrt(np.minimum(r,0).__pow__(2).mean(axis=0)*252)
        z[f'energy_{w}'] = (r**2).sum(axis=0)
        x = np.arange(w)-(w-1)/2
        z[f'slope_{w}'] = (x @ log[-w:])/(x@x)
    z['mom_risk'] = z['ret_63']/z['vol_63']
    z['dd_21'] = c[-1]/c[-21:].max(axis=0)-1
    z['eff_63'] = np.abs(lr[-63:].sum(axis=0))/np.abs(lr[-63:]).sum(axis=0)
    z['directional_energy_63'] = lr[-63:].sum(axis=0)**2/z['energy_63']
    for w in [21,63]:
        z[f'mom_{w}_5'] = c[-6]/c[-w-1]-1
    z['acc_5_21'] = z['ret_5']-(5/21)*z['ret_21']
    z['acc_21_63'] = z['ret_21']-z['ret_63']/3
    z['jerk'] = z['ret_3']-.3*z['ret_10']-z['acc_5_21']
    z['boll_z20'] = (c[-1]-c[-20:].mean(axis=0))/c[-20:].std(axis=0,ddof=1)
    delta = np.diff(c[-15:],axis=0)
    pos,neg = np.maximum(delta,0).mean(axis=0),-np.minimum(delta,0).mean(axis=0)
    z['rsi14'] = np.where(neg>0,100-100/(1+pos/neg),np.nan)
    a,b = lr[-20:],lr[-21:-1]
    a,b = a-np.nanmean(a,axis=0),b-np.nanmean(b,axis=0)
    z['autocorr1_21'] = np.nansum(a*b,axis=0)/np.sqrt(np.nansum(a*a,axis=0)*np.nansum(b*b,axis=0))
    r=lr[-64:]-np.nanmean(lr[-64:],axis=0)
    p = np.abs(np.fft.rfft(np.nan_to_num(r),axis=0))[1:]**2
    z['dominant_energy64'] = p.max(axis=0)/p.sum(axis=0)
    tr = np.maximum.reduce([h[-63:]-l[-63:],np.abs(h[-63:]-c[-64:-1]),np.abs(l[-63:]-c[-64:-1])])
    z['intraday_mean5'] = (c[-5:]/o[-5:]-1).mean(axis=0)
    z['atr_14'] = tr[-14:].mean(axis=0)/c[-1]
    z['atr_ratio'] = tr[-14:].mean(axis=0)/tr.mean(axis=0)
    for short,long in [(5,20),(20,63)]:
        z[f'volume_ratio{short}_{long}'] = v[-short:].mean(axis=0)/v[-long:].mean(axis=0)-1
    return pd.DataFrame(z).replace([np.inf,-np.inf],np.nan)


def panel(market,cache,cut=None):
    cat = metadata(market)
    plans = pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query('market == @market')
    with np.load(cache/(market+'.npz')) as bars:
        names=bars['names']
        dates=pd.DatetimeIndex(bars['dates'])
        n=len(dates) if cut is None else dates.searchsorted(pd.Timestamp(cut),side='right')
        dates=dates[:n]
        o,h,l,c,v=[bars[k][:n] for k in ['open','high','low','close','volume']]
    monthly = dates[~dates.to_period('M').duplicated()]
    monthly = monthly[monthly.year<2020].union(pd.DatetimeIndex(plans.date).intersection(dates))
    origins = monthly.union(dates[~dates.to_period('W-FRI').duplicated()])
    rotations = set(monthly)
    rows=[]
    for day in origins:
        i=dates.get_loc(day)
        if i<127:
            continue
        past=c[i-127:i]
        r=np.diff(np.log(past),axis=0)
        count=np.isfinite(r).sum(axis=0)
        # Activity is decided at the prior close, before seeing entry or exit.
        good=np.isfinite(past[-1]) & (count>=100) & (np.nanstd(r,axis=0)>1e-6)
        ids=np.flatnonzero(good)
        if len(ids)<8:
            continue
        values=np.nanmedian(v[i-63:i,ids]*past[-63:,ids],axis=0)
        reps=pd.DataFrame({'ij':ids,'family':cat.family.reindex(names[ids]).to_numpy(),'n':count[ids],
                           'adv':values,'ticker':names[ids]})
        reps=reps.sort_values(['n','adv','ticker'],ascending=[False,False,True]).drop_duplicates('family')
        ids=reps.ij.to_numpy()
        if len(ids)<8:
            continue
        local,labels,_=cluster_sample(r[:,ids],np.ones(len(ids),dtype=bool))
        ids=ids[local]
        f=features(*(x[i-127:i,ids] for x in (c,o,h,l,v)))
        g=f.groupby(labels)
        for k in ['ret_21','acc_5_21','eff_63','vol_63']:
            avg=g[k].transform('mean')
            f['cluster_'+k+'_mean']=avg
            f[k+'_vs_cluster']=f[k]-avg
            f[k+'_cluster']=g[k].rank(pct=True)
        f['cluster_breadth63']=f.ret_63.gt(0).groupby(labels).transform('mean')
        # Original rank transform after restricting eligibility and deduplicating families.
        x=f[ALL].rank(pct=True)
        # Faber comparator requires actual endpoint for all five lookbacks.
        if i>=253:
            x['faber']=np.mean([c[i-1,ids]/c[i-1-w,ids]-1 for w in (21,63,126,189,252)],axis=0)
        else:
            x['faber']=np.nan
        x['ticker']=names[ids]
        x['cluster_id']=labels
        x['date']=day
        x['known']=dates[i-1]
        x['monthly']=day in rotations
        if day in rotations:
            j=monthly.searchsorted(day,side='right')
            end=monthly[j] if j<len(monthly) else pd.NaT
        else:
            end=dates[i+21] if i+21<len(dates) else pd.NaT
        x['end']=end
        x['y']=o[dates.get_loc(end),ids]/o[i,ids]-1 if pd.notna(end) else np.nan
        x['y_rank']=x.y.rank(pct=True)
        x['target']=(.5*x.y_rank+.5*x.y_rank.ge(.9)).where(x.y.notna())
        rows.append(x)
    data=pd.concat(rows,ignore_index=True)
    data['family']=cat.family.reindex(data.ticker).to_numpy()
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('market',choices=MARKETS)
    parser.add_argument('--cut')
    args=parser.parse_args()
    with warnings.catch_warnings(),np.errstate(all='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        frame=panel(args.market,args.cache,args.cut)
    frame.to_pickle(args.cache/(args.market+('_prefix' if args.cut else '')+'.pkl'))
    print(args.market,len(frame),frame.date.min(),frame.date.max(),flush=True)
