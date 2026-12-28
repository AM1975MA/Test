"""Verifica indipendente W27. Dalla radice del progetto, senza importare il motore di stima."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[v]='1'
import pandas as pd, numpy as np
from pathlib import Path
import multiprocessing as mp

PATH=Path('W27/privato')
L=np.array([1.,.1,.01])
KEY=['area','g','t','settore','orizzonte']
NAMES=['m21','vol','mem','pos','f21','f63','a5','a10','c5','ca','cs']
MODELS=np.arange(16)
BLOCK=np.array([0,0,1,1,2,2,4,4,8,8,8])
COLUMNS=[np.flatnonzero((BLOCK & i)==BLOCK) for i in MODELS]

def ridge(X, y, Z):
    # Imputazione sulle sole osservazioni del fit. Variabili mancanti neutre.
    nn=np.maximum(np.isfinite(X).sum(0),1)
    mu=np.nansum(X,axis=0)/nn
    X=np.nan_to_num(X-mu)
    sd=np.sqrt(np.sum(X*X,axis=0)/nn)
    sd[sd<1.e-10]=1.
    X/=sd; Z=np.nan_to_num((Z-mu)/sd)
    y0=y.mean(); yc=y-y0
    p=np.empty((len(Z),len(COLUMNS),3))
    for j,k in enumerate(COLUMNS):
        # Decomposizione diretta senza inverse o equazioni normali
        U,s,Vt=np.linalg.svd(X[:,k],full_matrices=False)
        factor=((U.T @ yc)*s)[:,None]/(s[:,None]**2+len(y)*L)
        p[:,j,:]=y0+(Z[:,k]@Vt.T)@factor
    return np.clip(p,.01,.99)

def calibrate(group):
    (area,g),df=group
    tm=df.t.to_numpy()
    sec=df.settore.to_numpy()
    date=lambda col:df[col].to_numpy(dtype='datetime64[D]').astype(int)
    cutoff,date0,entry=date('taglio'),date('ultima'),date('apertura')
    assert np.all((cutoff<date0)&(date0<entry)&(entry<date('fine5'))&(date('fine5')<date('fine')))
    dip=df.m21.to_numpy()<0
    output=[]
    xy=df[['m21','m63']].to_numpy(float)
    inputs=df.reindex(columns=NAMES).to_numpy(float)
    for sector in np.unique(sec[dip & (tm>=24)]):
        omit=sec==sector
        # In ogni mese escludere il settore obiettivo e il settore della riga.
        # Confronto con tutti gli altri settori indipendentemente dal segno.
        X=inputs.copy()
        for h in range(2):
            good=(~omit) & np.isfinite(xy[:,h])
            n=np.bincount(tm[good],minlength=58)[tm]-good.astype(int)
            total=np.bincount(tm[good],weights=xy[good,h],minlength=58)[tm]-np.where(good,xy[:,h],0.)
            X[:,4+h]=xy[:,h]-total/np.where(n>0,n,np.nan)
        for label,target,stop in [('mese','y','fine'),('5s','y5','fine5')]:
            end=date(stop)
            ret=df[target].to_numpy(float)
            y=(ret>0).astype(float)
            eligible=dip & ~omit & np.isfinite(ret)
            penalty_loss=[]
            for j in np.unique(tm[dip]):
                now=(tm==j)
                cut=cutoff[now][0]
                fit=eligible&(end<=cut)
                if np.unique(tm[fit]).size<8 or np.unique(y[fit]).size!=2:continue
                val=eligible&now
                ext=omit&dip&now&(j>=24)
                if not (val.any() or ext.any()):continue
                assert not omit[fit|val].any() and tm[fit].max()<j
                z=np.r_[np.flatnonzero(val),np.flatnonzero(ext)]
                p=ridge(X[fit],y[fit],X[z])
                if ext.any():
                    assert ext.sum()==1
                    prev=[(m,e,a) for m,e,a in penalty_loss if e<=cut][-6:]
                    if len(prev)==6:
                        winner=np.argmin(np.mean([a for _,_,a in prev],axis=0),axis=1)
                        output.append([area,g,j,sector,label,y[fit].mean(),fit.sum(),end[fit].max(),*[m for m,e,a in prev],
                                      *p[-1,MODELS,winner],*L[winner]])
                if val.any():
                    penalty_loss.append((j,end[val].max(),np.mean((p[:val.sum()]-y[val,None,None])**2,axis=0)))
    return output

def recompute():
    df=pd.read_csv(PATH/'pannello.csv.gz',float_precision='round_trip')
    assert not df.duplicated(KEY[:-1]).any()
    assert df.groupby(['area','g']).ngroups==93
    with mp.Pool(3) as pool:
        out=[r for rows in pool.imap(calibrate,df.groupby(['area','g']),chunksize=1) for r in rows]
    return pd.DataFrame(out,columns=KEY+['freq','nfit','last']+['fold'+str(i) for i in range(6)]+['p'+str(i) for i in MODELS]+['l'+str(i) for i in MODELS])

def verify(a,b):
    v=pd.read_csv(PATH/'tarature.csv.gz',float_precision='round_trip')
    b=b.merge(v[KEY+['v'+str(i) for i in range(6)]],on=KEY,validate='1:1')
    panel=pd.read_csv(PATH/'pannello.csv.gz',float_precision='round_trip')
    omitted=pd.read_csv(PATH/'omessi.csv.gz')
    expected=panel[(panel.t>=24)&(panel.m21<0)][KEY[:-1]].merge(pd.DataFrame({'orizzonte':['mese','5s']}),how='cross')
    check=expected.merge(a[KEY],on=KEY,how='outer',indicator=True,validate='1:1')
    assert not check._merge.eq('right_only').any()
    assert set(map(tuple,check.loc[check._merge.eq('left_only'),KEY].values))==set(map(tuple,omitted[KEY].values))
    s=a.merge(b,on=KEY,how='outer',suffixes=['_svd','_orig'],indicator=True,validate='1:1')
    assert s._merge.eq('both').all(),s[~s._merge.eq('both')][KEY+['_merge']].head()
    np.testing.assert_equal(s['nfit'].values,s['n'].values)
    np.testing.assert_equal(s['last'].values,s['maturazione'].to_numpy(dtype='datetime64[D]').astype(int))
    for j in range(6):
        np.testing.assert_equal(s['fold'+str(j)].values,s['v'+str(j)].values)
    def mat(prefix,tail):
        return s[[prefix+str(i)+tail for i in MODELS]].to_numpy()
    p=mat('p','_svd');ref=mat('p','_orig')
    s['delta_calib']=(mat('l','_svd')!=mat('l','_orig')).sum(1)
    s['delta_freq']=(s['freq_svd']-s['freq_orig']).abs()
    s['delta_p']=np.abs(p-ref).max(1)
    s['delta_segno']=((p>=.5)!=(ref>=.5)).sum(1)
    s['delta_base_completo']=(p[:,0]>=.5)!=(p[:,15]>=.5)
    s['insieme']=np.where(s.g.eq('FULL'),'intero','panieri')
    s['r']=np.where(s.orizzonte.eq('mese'),s.y,s.y5)
    s['predizioni']=len(MODELS)
    s['mesi_gap']=s.t-s.fold5
    k=['area','orizzonte','insieme']
    stats=s.groupby(k).agg(gruppi=('g','nunique'),casi=('t','size'),valutabili=('r','count'),stime=('predizioni','sum'),
                           mesi_fit_min=('n_mesi','min'),distanza_min_ultima_validazione=('mesi_gap','min'),
                           max_errore_p=('delta_p','max'),max_errore_freq=('delta_freq','max'),
                           penali_discordi=('delta_calib','sum'),segni_discordi=('delta_segno','sum'),
                           cambi_base_completo=('delta_base_completo','sum'))
    print(stats.to_string())
    assert s.delta_freq.max()<1.e-12 and s.delta_p.max()<1.e-10 and s.delta_calib.sum()==0 and s.delta_segno.sum()==0
    stats.to_csv('W27/revisione/stime.csv',float_format='%.1e')
    # Controprova del segno degli scarti medi di Brier nell'insieme dei panieri.
    from itertools import permutations
    ok=s.r.notna()&s.insieme.eq('panieri')
    y=(s.r.to_numpy()>0).astype(float)
    s['base']=(p[:,0]-y)**2-(p[:,15]-y)**2
    s['frequenza']=(s.freq_svd-y)**2-(p[:,15]-y)**2
    loss=(p-y[:,None])**2
    increments=np.zeros((len(p),4))
    for perm in permutations(range(4)):
        mask=0
        for j in perm:
            increments[:,j]+=(loss[:,mask]-loss[:,mask+(1<<j)])/24.
            mask+=1<<j
    np.testing.assert_allclose(increments.sum(1),s.base,rtol=0.,atol=2.e-15)
    for j,k in enumerate('MFAC'):
        s[k]=increments[:,j]
    cols=['base','frequenza',*'MFAC']
    z=s[ok].groupby(['area','orizzonte','t','g'])[cols].mean().groupby(level=[0,1,2]).mean()
    print('Tutti i mesi');print(z.groupby(level=[0,1]).mean().to_string())
    print('Fino al 2025');print(z[z.index.get_level_values('t')<48].groupby(level=[0,1]).mean().to_string())
    # Seme separato. La statistica resta sincronizzata tra i 36 contrasti.
    history=z.unstack([0,1]).reindex(range(24,58))
    a=history.to_numpy()
    obs=np.nanmean(a,axis=0)
    gen=np.random.default_rng(2781)
    draws=[]
    for _ in range(100):
        starts=gen.integers(0,34,size=(100,6,1))
        idx=((starts+np.arange(6))%34).reshape(100,36)[:,:34]
        draws.extend(np.nanmean(a[idx],axis=1))
    draws=np.array(draws);assert draws.shape==(10000,36) and np.isfinite(draws).all()
    sd=draws.std(axis=0,ddof=1)
    crit=np.quantile(np.max(np.abs((draws-obs)/sd),axis=1),.95)
    print('Soglia di controllo',crit)
    tab=pd.DataFrame({'media':obs,'inf':obs-crit*sd,'sup':obs+crit*sd},index=history.columns)
    print(tab.to_string())

if __name__=='__main__':
    a=recompute()
    b=pd.read_csv(PATH/'stime.csv.gz',float_precision='round_trip')
    verify(a,b)
