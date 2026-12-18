import os,sys,io,zipfile,hashlib
sys.path.insert(0,'et140')
from predict import model,markets,read,np,pd,Path,logit
D=Path('et141')
names=['velocity','acceleration','delta_sd','skew','hhi','w1','rho']
base='mean_logit external breadth dispersion disagreement lag ewma square'.split()
refs={'H':base,'B':base+['velocity'],'M':['mean_logit']}
def bars(m):
    q=Path(os.environ.get('PERSEO_Q','inputs/ETF/Perseo_Q_Ricerca_20261213.zip'))
    assert hashlib.sha256(q.read_bytes()).hexdigest()=='471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424'
    with zipfile.ZipFile(q) as z:
        a=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
        dates=pd.DatetimeIndex(a['dates']);tick=pd.Index(a['names']);c=a['close'].copy()
        if m!='USA':
            t,u=[pd.read_csv(io.BytesIO(z.read('prova/data/'+n+'.csv')),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
            v=pd.concat([t,u[u.market.eq('TR')]]).query("market==@m and uso=='scambi'")
            i=dates.get_indexer(pd.to_datetime(v.day));j=tick.get_indexer(v.ticker)
            assert len(v)==dict(EU=21,TR=91)[m] and min(i)>=0 and min(j)>=0 and np.isnan(c[i,j]).all()
            c[i,j]=v.close.values
    return dates,tick,c
def calc(m):
    f=read('forecast')
    g=pd.read_csv('et139/'+m+'.csv',float_precision='round_trip')
    h=pd.read_csv('et140/features.csv',float_precision='round_trip').query('market==@m').set_index('date')
    dates,tick,c=bars(m);rows=[];last=None
    for d,v in g.groupby('date'):
        z=logit(v.P.values);sd=z.std();l=abs(z)
        assert np.isclose(sd,h.loc[d,'dispersion']) and np.isclose(np.average(z,weights=v.q),h.loc[d,'mean_logit'])
        w1=0 if last is None else abs(np.sort(z)-last).mean();last=np.sort(z)
        k=dates.get_loc(pd.Timestamp(d));j=tick.get_indexer(f.loc[v.row,'ticker'])
        assert min(j)>=0 and k>=64 and len(set(j))==10
        a=c[k-64:k,j]
        r=pd.DataFrame(np.where(a>0,a,np.nan)).pct_change(fill_method=None).iloc[1:]
        rho=r.corr(min_periods=42).values[np.triu_indices(10,1)]
        rows.append([d,str(dates[k-1].date()),np.isfinite(rho).sum(),np.nanmean(rho) if np.isfinite(rho).any() else 0,
            np.mean(((z-z.mean())/sd)**3) if sd else 0,((l/l.sum())**2).sum() if l.sum() else .1,w1])
    h=h.join(pd.DataFrame(rows,columns='date last_bar pairs rho skew hhi w1'.split()).set_index('date'))
    h['velocity']=h.mean_logit.diff().fillna(0);h['acceleration']=h.mean_logit.diff().diff().fillna(0)
    h['delta_sd']=h.dispersion.diff().fillna(0)
    assert np.allclose(h.change,h.velocity) and (h.last_bar<h.index).all() and np.isfinite(h[names].values).all()
    return h.reset_index()
def fit(m,h):
    y=read('outcome')
    w=pd.read_csv('et140/'+m+'.csv',float_precision='round_trip')
    past=[];out=[]
    for i,r in h.iterrows():
        ready=[v for v in past if v[0]<r.date]
        assert len(ready)==r.votes and sum(v[2] for v in ready)==r.positive
        train=h.iloc[[v[1] for v in ready]]
        target=[v[2] for v in ready]
        rec={'market':m,'date':r.date}
        for ref,cols in refs.items():
            for n in ['']+[a for a in names if a not in cols]:
                keys=cols+([n] if n else [])
                rec[ref+('_'+n if n else '')]=model(train[keys].values,target,h.loc[[i],keys].values)[0]
        g=w[w.date==r.date]
        assert np.isclose(rec['B'],rec['H_velocity']) and all(abs(rec[k]-g[k].iloc[0])<1e-6 for k in ['M','B'])
        out.append(rec)
        v=y.loc[g.row];s=int(v.up.sum())-int(v.dn.sum())
        if v.valid.all() and s:
            assert v.end.nunique()==1 and v.end.iloc[0]>r.date
            past.append((v.end.iloc[0],i,int(s>0)))
    return pd.DataFrame(out)
if __name__=='__main__':
    data=[calc(m) for m in markets]
    a=pd.concat(data);print(a.groupby('market').pairs.agg(['min','max','sum']))
    a.to_csv(D/'features.csv',index=False)
    pd.concat([fit(m,h) for m,h in zip(markets,data)]).to_csv(D/'predictions.csv',index=False)
