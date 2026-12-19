import pandas as pd,numpy as np,zipfile,io,os,glob
from pathlib import Path
D=Path('et161')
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
def train(k):
 h=5 if k==0 else k
 origin=np.flatnonzero(np.isfinite(Y[h])&(renew if k==0 else True))
 p=np.empty(len(test));mu0=np.empty(len(test));log=[]
 for month in np.unique(months):
    a,b=np.searchsorted(months,month,side='left'),np.searchsorted(months,month,side='right')
    t=i[test[a]];u=origin[:np.searchsorted(i[origin],t-h+1)]
    assert i[u[-1]]+h-1<t
    z=X[u];avg=np.nanmean(z,0);sd=np.nanstd(z,0)
    def norm(x):return np.nan_to_num((x-avg)/sd).clip(-5,5)
    y=Y[h][u]
    model=HistGradientBoostingRegressor(max_iter=40,max_leaf_nodes=7,min_samples_leaf=40,learning_rate=.06,l2_regularization=1,early_stopping=False,random_state=159)
    model.fit(norm(z),y)
    p[a:b]=model.predict(norm(X[test[a:b]]));mu0[a:b]=y.mean()
    log.append([m,k,month,day[t],day[i[u[-1]]+h-1],len(u),b-a,y.mean()])
    if month.endswith('-01') or month.endswith('2026-10'):print(m,k,month,len(u),flush=True)
 assert np.isfinite(p).all()
 return p.astype('f'),mu0.astype('f'),log
if __name__=='__main__':
 logs=[]
 for m in ['TR','EU','USA']:
    i,j,renew,day,tick,X,Y,R=panel(m)
    test=np.flatnonzero(day[i]>='2024');months=day[i[test]].astype('U7')
    print(m,len(i),len(test),flush=True)
    with get_context('fork').Pool(int(os.environ.get('WORKERS','6'))) as pool:res=pool.map(train,H+[0])
    for _,_,l in res:logs.extend(l)
    np.savez_compressed(D/(m+'.npz'),day=day,tick=tick,i=i[test].astype('i'),j=j[test].astype('i'),renew=renew[test],vol=X[test,3],H=H+[0],p=np.column_stack([r[0] for r in res]),base=np.column_stack([r[1] for r in res]),y=np.column_stack([Y[h][test] for h in H]).astype('f'),R=R[test])
    del i,j,renew,day,tick,X,Y,R,res
 pd.DataFrame(logs,columns='m model month date last ntrain test mean'.split()).to_csv(D/'train.csv',index=False)
