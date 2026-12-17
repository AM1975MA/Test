"""Build only from prior bars, existing predictions and strictly matured history."""
import numpy as np,pandas as pd,glob,hashlib,io,zipfile
from pathlib import Path
out=Path('et126/out');out.mkdir(exist_ok=True)
M=['USA','EU','TR'];key=['market','date'];ID=key+['ticker']
def rd(path):return pd.read_csv(path,float_precision='round_trip')
def many(p):return pd.concat([rd(x) for x in sorted(glob.glob(p))],ignore_index=True)
q=Path('inputs/ETF/Perseo_Q_Ricerca_20261213.zip')
assert hashlib.sha256(q.read_bytes()).hexdigest()=='471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424'
def data(m):
    with zipfile.ZipFile(q) as f:
        d=np.load(io.BytesIO(f.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
        a={k:d[k] for k in ('names','dates','volume','close','open')}
        if m=='USA':return a
        t=rd(io.BytesIO(f.read('prova/data/d_variazioni.csv')))
        u=rd(io.BytesIO(f.read('prova/data/d_ottobre_locale.csv')))
        v=pd.concat([t,u[u.market.eq('TR')]]).query("market==@m and uso=='scambi'")
        assert len(v)==dict(EU=21,TR=91)[m]
        i=pd.DatetimeIndex(a['dates']).get_indexer(pd.to_datetime(v.day))
        j=pd.Index(a['names']).get_indexer(v.ticker)
        assert i.min()>=0 and j.min()>=0 and np.isnan(a['close'][i,j]).all()
        for c in ('volume','close','open'):a[c][i,j]=v[c].to_numpy()
        return a
def plans():
    with zipfile.ZipFile(q) as f:return rd(io.BytesIO(f.read('strategia/risultati/regole_piani.csv'))).dropna(subset=['a']).set_index(key)
def cov(d,idx,i,j):
    a=d['close'][i:j,idx];r=a[1:]/a[:-1]-1
    r=r[np.isfinite(r).all(1)]
    if len(r)<max(10,.8*(j-i-1)):return np.full((2,2),np.nan)
    return np.cov(r.T)
def annual_key(date):return str(pd.Period(date,freq='Q').start_time.date())
def build():
    s=many('et119/out/forecast_*.gz')
    p=plans();e=rd('et99/out/scored_held.csv')
    rows=[];fam=[]
    for m in M:
        d=data(m);names=pd.Index(d['names']);day=pd.DatetimeIndex(d['dates'])
        hist=[]
        for date,g in s[s.market==m].groupby('date'):
            v=p.loc[(m,date)];assert v.known<date
            k=day.get_loc(date);idx=names.get_indexer([v.a,v.b]);assert idx.min()>=0 and k>126
            z=dict(market=m,date=date,w_f7=v.w7,w_unica=v.weight_a,w_half=.5)
            for l in [21,63,126]:
                c=cov(d,idx,k-l-1,k)
                z['cov'+str(l)]=c[0,1]
                if l==63:
                    sd=np.sqrt(c.diagonal());z['w_iv']=sd[1]/sd.sum()
                    z['w_mv']=np.clip((c[1,1]-c[0,1])/(np.trace(c)-2*c[0,1]),0,1)
            # Archive stores observations. History used only after its maturity.
            past=[a for a in hist if isinstance(a[0],str) and a[0]<date]
            now=e[(e.market==m)&(e.date==date)].set_index('ticker').loc[[v.a,v.b]]
            assert len(now)==2
            if len(past)>=12:
                y=np.concatenate([a[1] for a in past]);u=np.concatenate([a[2] for a in past])
                for i in [0,1]:
                    for method,x in [('flat',y),('scale',u*sd[i])]:
                        z[method+'_lo'+str(i)],z[method+'_hi'+str(i)]=np.quantile(x,[.1,.9])
            if now.scored.all() and np.isfinite(sd).all() and sd.min()>0:
                hist.append((now.end.iloc[0],now.gap.values,now.gap.values/sd))
            rows.append(z)
            h=g[g.hist100 & g.same_family].copy()
            jj=names.get_indexer(h.ticker);assert jj.min()>=0
            h['active']=(d['volume'][k-63:k,jj]>0).sum(0)
            h['alpha']=h.sort_values('ticker').groupby('family_id').cumcount().eq(0)
            h['liquid']=h.sort_values(['active','ticker'],ascending=[False,True]).groupby('family_id').cumcount().eq(0)
            h['count']=h.groupby('family_id').ticker.transform('size')
            fam.append(h.loc[h['count']>=2,ID+['family_id','rep','alpha','liquid','count']])
    return pd.DataFrame(rows),pd.concat(fam,ignore_index=True)
def digest(df):return hashlib.sha256(df.to_csv(index=False,float_format='%.15g').encode()).hexdigest()
if __name__=='__main__':
    a,b=build()
    print(len(a),a.isna().sum(),len(b))
    (out/'frozen.txt').write_text('plans '+digest(a)+'\nfamilies '+digest(b)+'\n')
