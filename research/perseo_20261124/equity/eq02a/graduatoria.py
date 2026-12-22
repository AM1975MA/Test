"""EQ02A. Analisi ex post, nessun rendimento futuro nella decisione."""
import sys
sys.path.insert(0,"stock")
from ranking import np,pd,frame,fit,Path
out=Path('eq02a')
data=np.load('tmpstock/prezzi.npz')
et=np.load('tmp/prices_USA.npz')
dates=pd.DatetimeIndex(data['dates'])
names=pd.Index(data['tickers'])
sector=data['sector']
cal=1+np.flatnonzero(~dates.to_period('M').duplicated())
cal=cal[cal<len(dates)]
b=pd.Index(et['tickers']).get_loc('SPY')
def extend(key):
    return np.column_stack([data[key],et[key][:,b]])
with np.errstate(divide='ignore',invalid='ignore'):
    df,log=fit(frame(dates,names,dates[cal],extend('O'),data['H'],data['L'],extend('C'),data['volume']))
pd.testing.assert_frame_equal(log,pd.read_csv('stock/out/rank_u94.csv',parse_dates=['date','last_training_end']),atol=1e-12,rtol=1e-12)
o=data['O']
j,k=np.where(~np.isfinite(o))
o[j,k]=data['C'][j-1,k]
rows=[]
for p in pd.read_csv('eq02/out/A/coppie.csv').itertuples():
    i,h=dates.get_loc(p.piano),dates.get_loc(p.fine)
    signal=df.loc[df.date==dates[i]].set_index('ticker').forecast.reindex(names).to_numpy()
    r=o[h]/o[i]-1
    v=np.diff(np.log(o[i-64:i]),axis=0).std(axis=0,ddof=1)*np.sqrt(252)
    ids=np.flatnonzero(np.isfinite(signal))
    ordered=ids[np.lexsort((names[ids],-signal[ids]))]
    corr=pd.Series(signal).rank().corr(pd.Series(r).where(np.isfinite(signal)).rank())
    chosen=names.get_indexer([p.a,p.b])
    peers=[]
    for t in chosen:
        others=np.flatnonzero((sector==sector[t])&(np.arange(len(names))!=t))
        near=others[np.argsort(abs(v[others]-v[t]),kind='stable')[:10]]
        peers.append(r[near].mean())
    assert abs(r[chosen].mean()-p.r50)<1e-10
    rows.append(dict(year=dates[i].year,plan=p.piano,n=len(ids),rho=corr,
        top100=r[ordered[:100]].mean()-r.mean(),top20=r[ordered[:20]].mean()-r.mean(),
        top2=r[ordered[:2]].mean()-r.mean(),chosen=p.r50-r.mean(),
        same_pair=int(set(ordered[:2])==set(chosen)),vs_peers=p.r50-np.mean(peers)))
g=pd.DataFrame(rows)
assert len(g)==34
g.to_csv(out/'ranghi_mese.csv',index=False,float_format='%.11g')
a=g.groupby('year').mean(numeric_only=True)
a.to_csv(out/'ranghi_anno.csv',float_format='%.11g')
print(a.to_string())
print(g[g.year==2026].round(3).to_string(index=False))
