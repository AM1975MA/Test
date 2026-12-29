"""Verifica di tempi e separazione per S11, con alternative diagnostiche a etichette fissate."""
from pathlib import Path
import sys,warnings
import pandas as pd,numpy as np
warnings.filterwarnings('ignore',category=RuntimeWarning)
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
F=a/'inputs/Perseo_F29/frozen'
groups=['FULL']+[f'{k:02}{i}' for k in range(1,16) for i in 'AB']
M=['USA','EU','TR']
ps=pd.read_csv(a/'et12/dati/piani.csv',parse_dates=['date','prior','known'])
ps=ps[ps.date<'2026-11-02']
piani={};quotes={};frames={}
for j,m in enumerate(M):
    p=ps[ps.market==m].copy().reset_index(drop=True)
    with np.load(b/f'D2/tmp/prices_{m}.npz') as f:
        dates=pd.DatetimeIndex(f['dates'])
        C=np.where(f['low_observed'],f['C'],np.nan)
        O=np.where(f['observed'],f['O'],np.nan)
    test=p.date>=pd.Timestamp('2022-01-03')
    ix=dates.get_indexer(p.date)
    k=ix[test]
    ends=np.r_[k[1:],len(dates)-1]
    mature=np.minimum(ends+1,len(dates)-1)
    t=p.loc[test,['market','date','known','prior']].copy()
    t['i']=k
    t['j']=dates.searchsorted(t[['prior','known']].min(axis=1),side='right')-1
    t['cut']=dates[t.j]
    t['info_peso']=dates[k-1]
    t['end']=dates[ends]
    t['mature']=dates[mature].where(ends!=len(dates)-1)
    t['month']=t.date.dt.to_period('M').astype('int64')
    t['region']=j
    assert (t.cut<t.date).all() and (t.info_peso<t.date).all()
    frames[m]=t
    quotes[m]=(C,O)
master=pd.concat(frames.values(),ignore_index=True)
def features(m,ids):
    # La funzione riceve soltanto le 64 sedute che terminano alla data fissata.
    t=frames[m]
    C,O=quotes[m]
    row=(t.j.to_numpy()[:,None]-np.arange(63,-1,-1))[:,:,None]
    assert row.min()>=0 and np.all(row.max((1,2))<t.i.values)
    c=C[row,ids[:,None,:]];o=O[row,ids[:,None,:]][:,1:]
    lr=np.log(c[:,1:]/c[:,:-1])
    bal=np.log(c[:,1:]/o)-np.log(o/c[:,:-1])
    ok=((c[:,:-1]>0)&(c[:,1:]>0)&(o>0)).all(axis=2)
    r=np.where(ok,lr[:,:,1]-lr[:,:,0],np.nan);f=np.where(ok,bal[:,:,1]-bal[:,:,0],np.nan)
    s=r[:,-21:];nv=ok.sum(1);ns=ok[:,-21:].sum(1)
    scale=np.nanstd(r,axis=1,ddof=1);vol=np.nanstd(np.where(ok[:,:,None],lr,np.nan),axis=1,ddof=1)
    z=np.column_stack((np.nansum(s,1)/(scale*np.sqrt(ns)),np.nansum(r,1)/(scale*np.sqrt(nv)),np.nansum(f[:,-21:],1)/(scale*np.sqrt(ns)),np.nanmean(np.sign(s),1),np.log(vol[:,1]/vol[:,0])))
    bad=(nv<48)|(ns<16)|(scale<1e-12)|(vol.min(1)<1e-12)
    z[bad]=np.nan
    return z,bad
def fit(train,x,regions):
    z=train[np.isin(train[:,11],regions)]
    w=np.zeros(len(z))
    for j in regions:
        sel=z[:,11]==j;mo,idx,cnt=np.unique(z[sel,9],return_counts=True,return_inverse=True)
        if len(mo)<12:return np.full((len(x),2),np.nan)
        w[sel]=1/(len(regions)*len(mo)*cnt[idx])
    assert abs(w.sum()-1.)<1e-12
    a=z[:,:6];y=z[:,6:8];mu=w@a;std=np.sqrt(w@((a-mu)**2));std[std<1e-10]=1.
    h=np.clip((a-mu)/std,-3,3);v=np.clip((x-mu)/std,-3,3)
    av=w@h;prior=w@y;u=h-av
    beta=np.linalg.solve((u.T*w)@u+np.eye(6),(u.T*w)@(y-prior))
    pred=prior+(v-av)@beta
    pred[:,0]=np.clip(pred[:,0],0,1)
    return pred
def flip(y):return (y[:,0]>.5)&(y[:,1]>0)
folds=[];effects=[];audit=[]
for group in groups:
    with np.load(a/'W23/privato'/f'{group}_s11.npz') as f:data=f['I']
    assert len(master)==len(data)
    np.testing.assert_array_equal(data[:,9],master.month)
    np.testing.assert_array_equal(data[:,11],master.region)
    np.testing.assert_array_equal(data[:,10],master.mature.dt.to_period('M').astype('int64').where(master.mature.notna(),999999))
    for j,m in enumerate(M):
        with np.load(b/f'W19/privato/piani/{group}/{m}_B.npz') as f:raw=f['NO_CLUSTER'][0][frames[m].index]
        ids=raw[:,:2].astype(int).copy();w=raw[:,3];ids[w<.5]=ids[w<.5,::-1]
        z,bad=features(m,ids)
        h=np.where(bad,np.nan,(np.maximum(w,1-w)>.7).astype(float))
        np.testing.assert_allclose(np.column_stack((z,h)),data[data[:,11]==j,:6],atol=1.e-12,rtol=0)
    local=np.full((len(master),2),np.nan);cross=local.copy();base=local.copy()
    for q in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
        start=pd.Period(ordinal=q,freq='M').start_time
        eligible=np.isfinite(data[:,:12]).all(1)&master.mature.lt(start).values
        assert np.array_equal(eligible,np.isfinite(data[:,:12]).all(1)&(data[:,10]<q))
        train=data[eligible,:12]
        use=(data[:,9]>=q)&(data[:,9]<q+3)&np.isfinite(data[:,:6]).all(1)
        assert master.end[eligible].max()<start
        base[use]=fit(train,data[use,:6],[0,1,2])
        for j,m in enumerate(M):
            target=use&(data[:,11]==j)
            local[target]=fit(train,data[target,:6],[j])
            cross[target]=fit(train,data[target,:6],[k for k in range(3) if j!=k])
            own=eligible&(data[:,11]==j)
            folds.append(dict(gruppo=group,trimestre=start.date(),area=m,esempi_locali=own.sum(),esempi_altre_aree=eligible.sum()-own.sum(),ultimo_esito=master.end[eligible].max().date(),ultima_maturazione=master.mature[eligible].max().date(),decisioni_con_stima=target.sum(),solo_locali_diverse=(flip(local[target])!=flip(base[target])).sum(),solo_esterne_diverse=(flip(cross[target])!=flip(base[target])).sum()))
    np.testing.assert_allclose(base,data[:,12:14],atol=1.e-12,rtol=0)
    for j,m in enumerate(M):
        pos=np.flatnonzero(data[:,11]==j)
        active=np.isfinite(base[pos]).all(1)
        assert np.isfinite(local[pos][active]).all() and np.isfinite(cross[pos][active]).all()
        f=flip(base[pos]);l=flip(local[pos]);x=flip(cross[pos])
        d=master.date.iloc[pos].reset_index(drop=True)
        effects.append(dict(area=m,gruppo=group,decisioni=len(f),stime=active.sum(),inversioni=f.sum(),inversioni_con_sola_area=l.sum(),diverse_con_sola_area=(f!=l).sum(),prima_diversa_locale=d[f!=l].min().date() if (f!=l).any() else '',inversioni_con_altre_aree=x.sum(),diverse_con_altre_aree=(f!=x).sum(),scarti_sei_variabili=0,scarti_stime=0))
    if group=='FULL':
        t=master.drop(columns=['i','j','month','region']).copy()
        t['stima']=np.isfinite(base).all(1)
        t['cambio_solo_locale']=flip(base)!=flip(local)
        t['cambio_solo_esterno']=flip(base)!=flip(cross)
        t.to_csv(out/'date_s11.csv',index=False)
df=pd.DataFrame(effects);df.to_csv(out/'s11.csv',index=False)
pd.DataFrame(folds).to_csv(out/'trimestri_s11.csv',index=False)
print(df.groupby('area').sum(numeric_only=True).to_string())
print(df[df.gruppo=='FULL'].to_string(index=False))
