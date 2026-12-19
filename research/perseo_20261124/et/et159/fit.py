import pandas as pd,numpy as np,zipfile,io,os,glob
from pathlib import Path
D=Path('et159')
def load(k):return pd.concat([pd.read_csv(x) for x in sorted(glob.glob('et119/out/'+k+'_*.csv.gz'))],ignore_index=True)
f=load('forecast');y=load('outcome')
key=['market','date','ticker']
assert f[key].equals(y[key])
f=y.loc[f.ok&f.rep,key+['end','valid']].copy()
assert len(f)==58030 and not f.duplicated(key).any()
def prices(m):
 with zipfile.ZipFile(os.environ.get('PERSEO_Q','private/ETF/Perseo_Q_Ricerca_20261213.zip')) as z:
    d=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
    days=pd.DatetimeIndex(d['dates']);names=pd.Index(d['names'])
    o,c,v=[d[k].astype(float) for k in ['open','close','volume']]
    if m!='USA':
        t,u=[pd.read_csv(z.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
        a=pd.concat([t,u[u.market.eq('TR')]]).query('market==@m')
        i=days.get_indexer(pd.to_datetime(a.day));j=names.get_indexer(a.ticker)
        assert min(i)>=0 and min(j)>=0
        c[i,j]=a.close.values;ok=a.uso.values=='scambi'
        v[i[ok],j[ok]]=a.volume.values[ok];o[i[ok],j[ok]]=a.open.values[ok]
    return days,names,o,c,v
def panel(m,g):
 days,names,o,c,v=prices(m)
 rows=[]
 for date,h in g.groupby('date'):
    h=h.copy();i=days.get_loc(date);j=names.get_indexer(h.ticker)
    assert min(j)>=0 and i>=64
    b=c[i-64:i,j].copy();b[b<=0]=np.nan
    for k in [5,21,63]:h['r'+str(k)]=b[-1]/b[-1-k]-1
    h['vol']=np.log(b[-21:]/b[-22:-1]).std(0)
    h['dd']=b[-1]/b[-63:].max(0)-1;h['prev']=b[-21:].mean(0)/b[-22]-1
    end=h.end.iloc[0]
    if pd.notna(end):
        l=days.get_loc(end);assert 12<=l-i<=27,(date,end)
        x=np.vstack([o[i,j],c[i:l,j],o[l,j]])
        ok=h.valid.to_numpy()&(x>0).all(0)&np.isfinite(x).all(0)&(v[i:l+1,j]>0).all(0)
        x[:,~ok]=np.nan
        r=x[1:]/x[0]-1;h['F']=r[-1];h['A']=r[:-1].mean(0);h['last']=r[-2]
        h['S']=(x[1:]/x[:-1]-1).sum(0);h['time']=(r[:-1]>0).mean(0)
        h.loc[~ok,'time']=np.nan
        a=r[:-1];t=np.arange(1,len(a)+1)[:,None]
        h['L']=np.log1p(a).mean(0);h['P']=np.maximum(a,0).mean(0);h['N']=np.maximum(-a,0).mean(0)
        resid=a-t*(t*a).sum(0)/(t*t).sum()
        h['G']=h.A-.5*np.sqrt((resid**2).mean(0));h['late']=x[-1]/x[5]-1
    rows.append(h)
 return pd.concat(rows).reset_index(drop=True)
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
targets=list('AFLGPN')
log=[]
def predict(h,m):
 x=h[['r5','r21','r63','vol','dd','prev']].values
 for date,block in h[h.date>='2024'].groupby('date'):
    u=h.A.notna()&(h.end.fillna('9999')<date);assert (h.loc[u,'date']<date).all()
    z=x[u];mu=np.nanmean(z,0);sd=np.nanstd(z,0)
    X=np.nan_to_num((x-mu)/sd).clip(-5,5)
    Y=h.loc[u,targets].values
    T=X[u];n=len(T);T0=T-T.mean(0);V=X[block.index]
    w=np.linalg.solve(T0.T@T0+n*.1*np.eye(6),T0.T@(Y-Y.mean(0)))
    h.loc[block.index,['R'+k for k in targets]]=(V-T.mean(0))@w+Y.mean(0)
    h.loc[block.index,'meanA']=Y[:,0].mean()
    log.append([m,date,h.loc[u,'end'].max(),n,len(block)])
    for j,k in enumerate(targets):
        for name,model in [('H',HistGradientBoostingRegressor(max_iter=40,max_leaf_nodes=7,min_samples_leaf=40,learning_rate=.06,l2_regularization=1,early_stopping=False,random_state=159)),('E',ExtraTreesRegressor(n_estimators=32,max_depth=6,min_samples_leaf=40,random_state=159,n_jobs=1))]:
            h.loc[block.index,name+k]=model.fit(T,Y[:,j]).predict(V)
    if date[5:7] in ('01','10'):print(m,date,n,flush=True)
 for name in 'RHE':h[name+'D']=h[name+'P']-h[name+'N']
 return h[h.date>='2024'].copy()
if __name__=='__main__':
 t=pd.concat([predict(panel(m,g),m) for m,g in f.groupby('market')],ignore_index=True)
 assert t.groupby('market').date.nunique().eq(34).all()
 assert np.isfinite(t[[k+v for k in 'RHE' for v in 'AFLGPND']]).all().all()
 t.to_csv(D/'pred.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 pd.DataFrame(log,columns='m date last ntrain test'.split()).to_csv(D/'train.csv',index=False)
