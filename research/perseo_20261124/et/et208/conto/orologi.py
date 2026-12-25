"""Verifica degli 8 regressori di ET08 su ogni evento ammesso e su istanti del catalogo TR.
Non usa chiusure contemporanee alle proiezioni né dati successivi."""
from freno import *
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
def values(log,k,j,bm):
    def last(i):return log[k-i,j]
    def slope(a):
        u=np.arange(a)-(a-1)/2.
        return sum(last(a-i)*v for i,v in enumerate(u))/(u@u)
    def draw(ids):
        past=log[k[:,None]-np.arange(63,0,-1),ids[:,None]]
        return np.where(np.isfinite(past).sum(1)>=50,past[:,-1]-np.nanmax(past,1),np.nan)
    def vol(h,low):
        z=np.diff(log[k[:,None]-np.arange(h+1,0,-1),j[:,None]],axis=1)
        return np.where(np.isfinite(z).sum(1)>=low,np.nanstd(z,axis=1,ddof=1),np.nan)
    s=vol(63,50);s=np.where(s>0,s,np.nan)
    d=draw(np.full(len(k),bm));r=log[k-1,bm]-log[k-6,bm]
    alert=(np.exp(d)<=.92)|(np.exp(r)<=.95)
    b=slope(5)
    return np.column_stack((np.log(s),alert,b/s,(b-slope(21))/s,draw(j)/s,vol(10,8)/s,r,d))
rows=[]
def check(area,what,computed,archive):
    np.testing.assert_allclose(computed,archive,atol=1.e-7,rtol=1.e-8,equal_nan=True)
    for col,name in enumerate(PRE):
        rows.append([area,what,name,len(computed),np.nanmax(abs(computed[:,col]-archive[:,col]))])
z=panels()
for m in M:
    src=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')
    d=pd.DatetimeIndex(src['dates']);log=np.log(src['close']);bm=list(src['names']).index({'USA':'SPY','TR':'IE00B5BMR087','EU':'EXSA.DE'}[m])
    data=z[z.area==m]
    check(m,'stima',values(log,d.get_indexer(data.date),data.id.to_numpy(),bm),data[PRE].values)
    if m=='TR':
        dates=pd.DatetimeIndex(np.load(T/'prices_TR.npz')['dates'])
        ix=np.union1d(np.flatnonzero(~dates.to_period('M').duplicated())[:-1],dates.get_indexer(['2024-06-14','2025-06-30']))
        assert (ix>=0).all()
        x=np.load(T/'preTR.npz')['X']
        for sub in np.array_split(ix,12):
            i,j=np.where(np.isfinite(x[sub,:,0]))
            k=d.get_indexer(dates[sub[i]])
            check(m,'decisione_'+str(dates[sub[0]].date()),values(log,k,j,bm),x[sub[i],j,:])
df=pd.DataFrame(rows,columns='area test campo n errore_massimo'.split())
df.to_csv(R/'orologi.csv',index=False)
print(df.groupby(['area','campo']).agg({'n':'sum','errore_massimo':'max'}))
