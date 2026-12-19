import pandas as pd,numpy as np,zipfile,io,os,glob
from pathlib import Path
D=Path('et161')
def load(k):return pd.concat([pd.read_csv(x) for x in sorted(glob.glob('et119/out/'+k+'_*.csv.gz'))],ignore_index=True)
f=load('forecast')
key=['market','date','ticker']
import sys
f=f.loc[f.ok if 'all' in sys.argv else f.ok&f.rep,key].copy()
assert len(f) in [58030,84278] and not f.duplicated(key).any()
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

R=Path('inspect/prova/out')
def read(n):return pd.read_csv(R/('e_'+n),float_precision='round_trip')
ref=read('riferimento.csv')
op=read('apertura.csv')
fills=read('eseguiti.csv.gz').query("arm=='UNICA' and scenario=='base'")
def data(m):
 d=ref.query("market==@m and date>='2022'").set_index('date')
 a,n,o,c,v=prices(m)
 O=pd.DataFrame(o,index=a,columns=n).where(lambda x:x>0).fillna(pd.DataFrame(c,index=a,columns=n).ffill().shift())
 P=O.reindex(pd.to_datetime(d.index));P.index=d.index
 g=f[f.market==m].copy()
 fam=load('forecast').query("market==@m").set_index(['date','ticker']).family_id
 u=op.query("market==@m and date>='2022'").copy()
 b=fills.query("market==@m and date>='2022'")
 W=u.pivot(index='date',columns='ticker',values='qty').reindex_like(P).fillna(0)*P.div(d.nav,axis=0)
 W=W.fillna(0)
 fee=-b.groupby('date').fee.sum().reindex(d.index,fill_value=0)/d.nav
 s=b.query("kind=='STOP'").copy()
 s['gap']=-s.quantity*(s.price.to_numpy()-P.shift(-1).values[P.index.get_indexer(s.date),n.get_indexer(s.ticker)])
 stop=s.groupby('date').gap.sum().reindex(d.index,fill_value=0)/d.nav
 ret=P.shift(-1)/P-1
 err=d.nav.shift(-1)/d.nav-1-(W*ret).sum(axis=1)-fee-stop
 print(m,'err',err.abs().max(),err.abs().idxmax(),'n',sum(err.abs()>1e-8),'fees',np.max(abs(b.fee-1-b.notional.abs()*.0015)),'O gaps',P.isna().sum().sum(), 'unknown',set(g.ticker)-set(n))
 return d,O,g,fam,W,fee,stop,ret,err
if __name__=='__main__':
 for m in ['USA','EU','TR']:data(m)
