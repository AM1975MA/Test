import pandas as pd,numpy as np,zipfile,io,os,glob
from pathlib import Path
D=Path('et162')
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

from sklearn.ensemble import HistGradientBoostingRegressor
from multiprocessing import get_context
H=[1,2,3,5,7,10,15,20]
def panel(m):
 days,names,o,c,v=prices(m)
 g=f[f.market==m]
 plans=sorted(g.date.unique())
 I=[];J=[];M=[]
 for dt,end in zip(plans,plans[1:]+['2026-11-01']):
    j=names.get_indexer(g[g.date==dt].ticker)
    i=np.arange(days.get_loc(dt),days.searchsorted(end))
    assert min(j)>=0 and len(set(j))==len(j)
    I.extend(np.repeat(i,len(j)));J.extend(np.tile(j,len(i)));M.extend(np.repeat(i==i[0],len(j)))
 i=np.array(I);j=np.array(J);renew=np.array(M)
 assert renew.sum()==len(g) and i.min()>64
 c[c<=0]=np.nan
 with np.errstate(divide='ignore',invalid='ignore'):
    frame=pd.DataFrame(c)
    x=[c[i-1,j]/c[i-h-1,j]-1 for h in [5,21,63]]
    x+=[np.log(frame).diff().rolling(21).std(ddof=0).values[i-1,j],c[i-1,j]/frame.rolling(63).max().values[i-1,j]-1,frame.rolling(21).mean().values[i-1,j]/c[i-22,j]-1]
    X=np.column_stack(x);X[~np.isfinite(X)]=np.nan
    op=o[i,j];ok=(op>0)&np.isfinite(op)
    total=np.zeros(len(i));out=[];Y={}
    for h in range(1,26):
        a=i+h-1;b=np.minimum(a,len(c)-1)
        close=c[b,j]
        ok&=(a<len(c))&np.isfinite(close)&(close>0)&(v[b,j]>0)&np.isfinite(v[b,j])
        r=np.where(ok,close/op-1,np.nan)
        out.append(r.astype('f'));total+=np.log1p(r)
        if h in H:Y[h]=total/h
 return i,j,renew,days.strftime('%Y-%m-%d').to_numpy(dtype='U10'),names.to_numpy(dtype='U48'),X,Y,np.column_stack(out)
def factors(i,j,X,y):
 dates,g=np.unique(i,return_inverse=True)
 assert np.all(np.diff(dates)==1)
 n=len(dates)
 M=pd.Series(y).groupby(g).mean().to_numpy()
 Z=pd.DataFrame(X).groupby(g).median().to_numpy()
 # Origins through t-5 close by t-1.
 a=np.full((n,j.max()+1),np.nan)
 a[g,j]=y
 def rolling(v):return pd.DataFrame(v).rolling(63,min_periods=42).mean().shift(5).values[g,j]
 b=np.where(np.isfinite(a),M[:,None],np.nan)
 av=rolling(b)
 var=rolling(b*b)-av*av
 cov=rolling(a*b)-rolling(a)*av
 valid=var>1e-12
 beta=np.clip(np.divide(cov,var,out=np.ones_like(y),where=valid),-3,3)
 return dates,g,M,Z,beta,valid
def run(k):
 if k=='market':ix,features,target=dates,Z,M
 else:
    ix=i;features=np.column_stack([X,beta]) if k=='specific' else X
    target=y-M[g]*(beta if k=='specific' else 1)
 origin=np.flatnonzero(np.isfinite(target));p=np.empty(len(ix));p.fill(np.nan);hist=p.copy();logs=[]
 for month in np.unique(months[months>='2024']):
    t=dates[np.searchsorted(months,month)]
    a=np.searchsorted(day[ix].astype('U7'),month,side='left')
    b=np.searchsorted(day[ix].astype('U7'),month,side='right')
    u=origin[:np.searchsorted(ix[origin],t-4)]
    assert ix[u[-1]]+4<t and ix[a]==t
    z=features[u];avg=np.nanmean(z,0);sd=np.nanstd(z,0);sd[sd<1e-12]=1
    def norm(x):return np.nan_to_num((x-avg)/sd).clip(-5,5)
    model=HistGradientBoostingRegressor(max_iter=40,max_leaf_nodes=7,min_samples_leaf=40,learning_rate=.06,l2_regularization=1,early_stopping=False,random_state=159)
    model.fit(norm(z),target[u])
    p[a:b]=model.predict(norm(features[a:b]));hist[a:b]=target[u].mean()
    logs.append([m,k,month,day[t],day[ix[u[-1]]+4],len(u),b-a,hist[a]])
    if month.endswith('-01'):print(m,k,month,len(u),flush=True)
 sel=day[ix]>='2024'
 assert np.isfinite(p[sel]).all()
 return p[sel],hist[sel],logs
if __name__=='__main__':
 logs=[]
 for m in ['TR','EU','USA']:
    i,j,renew,day,tick,X,Y,R=panel(m)
    y=Y[5];dates,g,M,Z,beta,valid=factors(i,j,X,y)
    months=day[dates].astype('U7')
    test=day[i]>='2024'
    z=dict(np.load('et161/'+m+'.npz'))
    assert np.array_equal(i[test],z['i']) and np.array_equal(j[test],z['j']) and np.array_equal(y[test].astype('f'),z['y'][:,3],equal_nan=True)
    with get_context('fork').Pool(3) as pool:
        market,specific,unit=pool.map(run,['market','specific','unit'])
    for result in [market,specific,unit]:logs.extend(result[2])
    ix=g[test];ix=ix-ix.min()
    B=beta[test];mp=market[0][ix];mh=market[1][ix]
    pred=np.column_stack([z['p'][:,3],z['base'][:,3],B*mp+specific[0],mp+unit[0],B*mh+specific[0],B*mp])
    np.savez_compressed(D/(m+'.npz'),dates=day[i[test]],j=j[test],tick=tick,renew=renew[test],vol=X[test,3],Y=y[test],M=M[g[test]],beta=B,valid=valid[test],p=pred,models=['ET161','history','joint','unit','stable','factor'],mp=mp,mh=mh,sp=specific[0],sh=specific[1],R=R[test][:,[4,9,14,19]])
    del z,X,Y,R
 pd.DataFrame(logs,columns='m model month date last ntrain test mean'.split()).to_csv(D/'train.csv',index=False)
