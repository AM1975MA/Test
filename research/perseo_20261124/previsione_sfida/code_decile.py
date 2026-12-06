"""Previsioni dei due decili con volatilità, correlazione e segno condizionale."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.special import expit
from dati import FEATURES,MARKETS,WORK,state,market,read_one,save
from modelli import design,logistic,plan_weights


def labels(r,k,high=True):
    x=r if high else -r
    boundary=np.partition(x,len(x)-k)[-k]
    better=x>boundary; same=x==boundary
    return better+(k-better.sum())/same.sum()*same


def scales(r):
    n=np.isfinite(r).sum(axis=0)
    mean=np.nansum(r,axis=0)/np.maximum(n,1)
    centered=np.nan_to_num(r-mean)
    norm=np.linalg.norm(centered,axis=0)
    recency=.5**(np.arange(len(r)-1,-1,-1)/21)
    w=recency[:,None]*np.isfinite(r)
    w=w/np.maximum(w.sum(axis=0),1e-14)
    value=np.nan_to_num(r)
    mu=(w*value).sum(axis=0)
    sigma=np.sqrt((w*(value-mu)**2).sum(axis=0))
    ok=(n>=100)&(norm>1e-12)&(sigma>1e-12)
    return centered[:,ok]/norm[ok],sigma[ok],ok


def marginal(corr_factors,sigma,date,name):
    n=len(sigma);k=int(np.ceil(n*.10))
    rng=np.random.default_rng(np.random.SeedSequence([20261206,pd.Timestamp(date).toordinal(),MARKETS.index(name)]))
    frequency=np.zeros(n)
    for _ in range(8):
        sim=(rng.standard_normal((256,len(corr_factors)))@corr_factors)*sigma
        order=np.argpartition(sim,(k-1,n-k),axis=1)
        for subset in (order[:,:k],order[:,-k:]):
            frequency+=np.bincount(subset.ravel(),minlength=n)
    return (frequency+8*k/n)/(4096+8)


def prepare(name,out):
    for span in ('full','prefix'):
        base=state(name,span)
        panel=read_one(out,name,span)
        with np.load(WORK/'corrette'/(name+'.npz')) as bars:
            n=pd.DatetimeIndex(bars['dates']).searchsorted(base.days[-1],side='right')
            cal=pd.DatetimeIndex(bars['dates'][:n]);ids=pd.Index(bars['names']);px=bars['close'][:n]
        r=np.diff(np.log(px),axis=0,prepend=np.full((1,len(ids)),np.nan))
        bm=ids.get_loc(market.BM[name])
        output=[]
        for date,g in panel.groupby('date'):
            g=g.sort_values('ticker');j=cal.get_loc(date)
            z,sigma,ok=scales(r[j-126:j,ids.get_indexer(g.ticker)]-r[j-126:j,bm,None])
            if len(sigma)<10:continue
            f=g.loc[ok,['date','market','ticker','end','rank','ret',*FEATURES]].copy()
            f['sigma']=sigma
            f['band']=np.minimum(9,(f.sigma.rank(method='average',pct=True)*10-1e-9).astype(int))
            f['uniform']=np.ceil(len(f)/10)/len(f)
            f['dispersion']=marginal(z,sigma,date,name)
            present=f.ret.notna()
            f['upper']=f['lower']=np.nan
            if present.mean()>=.9 and np.isfinite(f.ret).sum()>=10:
                y=f.loc[present,'ret'].to_numpy();k=int(np.ceil(len(y)/10))
                f.loc[present,'upper']=labels(y,k,True)
                f.loc[present,'lower']=labels(y,k,False)
            output.append(f)
        d=pd.concat(output,ignore_index=True)
        save(d,out/f'distribuzione_{name}_{span}.csv.gz')
        if span=='full':saved=d
        else:
            common=saved[saved.date<=base.days[-1]].reset_index(drop=True)
            fixed=d.columns.difference(['ret','end','upper','lower'])
            pd.testing.assert_frame_equal(d[fixed],common[fixed])
            ok=d.end.notna()
            pd.testing.assert_frame_equal(d.loc[ok,['ret','end','upper','lower']],common.loc[ok,['ret','end','upper','lower']])


def fit(out,span,factors=False):
    data=pd.concat([pd.read_csv(out/f'distribuzione_{m}_{span}.csv.gz',parse_dates=['date','end']) for m in MARKETS],ignore_index=True)
    extra=[];tag=''
    if factors:
        from fattori import F,augment
        extra=F;tag='fattori_';data=augment(data,out,span)
    def values(g):
        return np.column_stack([g[FEATURES]-.5,g[extra]])
    data['month']=data.date.dt.to_period('M')
    grid=data[data.upper.notna()].groupby(['date','market','month','end','band'],as_index=False,observed=True)[['upper','lower']].mean()
    ext=data[data.upper.add(data.lower)>0].copy().reset_index(drop=True)
    ext['mass']=ext.upper+ext.lower;ext['y']=ext.upper/ext.mass
    H=np.column_stack([values(ext),np.stack([(ext.market==m).to_numpy() for m in MARKETS],axis=1)])
    output=[];coeff=[]
    for month,current in data.groupby('month'):
        train=ext[ext.end<month.start_time].copy()
        if train.month.nunique()<24:continue
        dates=train[['date','market','month']].drop_duplicates().set_index(['date','market'],drop=False)
        # One total unit per month, then equal markets, equal plans, equal mass within plan.
        nplan=dates.groupby(['month',dates.index.get_level_values('market')]).date.transform('size')
        nm=dates.groupby('month').market.transform('nunique')
        plan_w=pd.Series(1/(nplan*nm),index=dates.index)
        wt=train.mass/train.groupby(['date','market']).mass.transform('sum')
        wt*=plan_w.reindex(pd.MultiIndex.from_frame(train[['date','market']])).to_numpy()
        beta=logistic(H[train.index],train.y.to_numpy(),wt.to_numpy())
        coeff.append(dict(month=str(month),n_dates=len(dates),last_label=train.end.max(),**dict(zip(FEATURES+extra+list(MARKETS),beta))))
        past=grid[grid.end<month.start_time]
        avg=past.groupby(['month','market','band'],observed=True)[['upper','lower']].mean().groupby(['market','band']).agg(['sum','count'])
        for m,g in current.groupby('market'):
            ref=avg.loc[m].reindex(g.band) if m in avg.index.get_level_values(0) else pd.DataFrame()
            g=g.copy()
            for y in ('upper','lower'):
                g['vol_'+y]=((ref[y]['sum'].fillna(0).to_numpy()+12*g.uniform)/(ref[y]['count'].fillna(0).to_numpy()+12)
                              if not ref.empty else g.uniform)
            x=design(values(g),MARKETS.index(m));direction=expit(x@beta)
            total=(2*g.dispersion).clip(upper=1)
            g['conditional']=direction
            g['dir_upper']=total*direction;g['dir_lower']=total*(1-direction)
            output.append(g.drop(columns=[*FEATURES,*extra,'month','ret']))
    result=pd.concat(output,ignore_index=True)
    save(result,out/f'previsioni_decili_{tag}{span}.csv.gz')
    save(pd.DataFrame(coeff),out/f'coefficienti_decili_{tag}{span}.csv')
    return result


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action',choices=[*MARKETS,'fit']);a.add_argument('out',type=Path);a.add_argument('--fattori',action='store_true');p=a.parse_args()
    if p.action!='fit':prepare(p.action,p.out)
    else:
        f=fit(p.out,'full',p.fattori);s=fit(p.out,'prefix',p.fattori)
        c=f[f.date<='2024-06-14'].reset_index(drop=True)
        fixed=s.columns.difference(['end','upper','lower'])
        pd.testing.assert_frame_equal(s[fixed],c[fixed],atol=1e-9,rtol=1e-9)
        ok=s.end.notna();pd.testing.assert_frame_equal(s.loc[ok,['end','upper','lower']],c.loc[ok,['end','upper','lower']])
