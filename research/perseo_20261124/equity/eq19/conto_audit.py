"""Verifica sul nastro esportato. Controlla volumi, redditi lordi, sede storica e gli 83 saldi mensili."""
import numpy as np
import pandas as pd
from conto import D,R,cols_key,export

tot=pd.read_csv(R/'conto.csv.gz')
tot=tot[tot.versione!='EQ14'].set_index(cols_key).sort_index()
x=pd.read_csv(R/'conto_mesi.csv.gz').set_index(cols_key).loc[tot.index]
a=np.load('tmp12/prices_TR.npz'); dates=pd.DatetimeIndex(a['dates']); names=a['tickers'][:-2]
z=np.load('tmp17/barre.npz');raw=z['raw']
ix=dates.get_indexer(x.columns);assert len(ix)==83 and ix[-1]==len(dates)-1
op=raw[:,:,0];div=np.nan_to_num(raw[:,:,5])
assert np.all(np.nan_to_num(raw[:,:,6],nan=1)==1)
ok=(op>0)&np.isfinite(op)&(z['pc']>0)
price=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
totals=np.cumsum(div,axis=0)
ex=pd.read_csv('tmp17/conflitti.csv').query("tipo=='da verificare' and area=='TR'")
assert not ex.duplicated(['codice','data']).any()
cat=pd.read_csv('orig/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv',index_col='isin').loc[names]
start=pd.to_datetime(cat.listing_first_date).to_numpy()
late=(dates.to_numpy()[:,None]<start[None,:]); absent=np.isnat(start)
conflicts=np.zeros(op.shape,dtype=bool)
iv=dates.get_indexer(ex.data);ic=pd.Index(names).get_indexer(ex.codice)
assert np.all(ic>=0)
conflicts[iv[iv>=0],ic[iv>=0]]=True
# Verifica dei flussi in blocchi mensili. Per una quantità firmata comprata a k, le
# distribuzioni spettanti al saldo di m sono quelle nell'intervallo (k,m].
def check(key,orders):
    row=tot.loc[key]
    k=orders.seduta.to_numpy(); i=orders.id.to_numpy(); q=orders.quantita.to_numpy()
    assert np.all(np.diff(k)>=0)
    fee=orders.costo.to_numpy()
    assert (np.abs(orders.prezzo.to_numpy()-op[k,i])<1e-8).all() and (orders['isin'].to_numpy()==names[i]).all()
    assert (dates.take(k).to_numpy()==orders.data.to_numpy(dtype='datetime64[ns]')).all()
    valid=orders.barra_valida.to_numpy().astype(bool)
    further=(np.abs(q)>np.nan_to_num(raw[k,i,4])+1e-8)
    if key[0]=='volume':assert not ((q>0)&further).any() and np.all(valid)
    cost0=1+np.abs(q*op[k,i])*(.003 if key[-1] in ('costo','congiunto') else .0015)
    cost0+=np.where(q< -orders.soglia_vendita.to_numpy()-1e-7,.005*np.abs(q*op[k,i]),0)
    assert np.max(np.abs(fee-cost0))<1e-7
    cal=ix[:,None];after=cal>k
    nav=10000+(after*(q*(price[cal,i]-op[k,i]+totals[cal,i]-totals[k,i])-fee)).sum(1)
    delta=np.max(np.abs(nav-x.loc[key].to_numpy()))
    assert delta<2e-6 and abs(nav[-1]-row.finale)<2e-6,(key,delta)
    return [*key,len(k),delta,late[k,i].sum(),absent[i].sum(),conflicts[k,i].sum(),(~valid).sum(),((q>0)&further).sum(),((q<0)&further).sum()]
rows=[];tail=pd.DataFrame()
for chunk in pd.read_csv(D/'conto_ordini.csv.gz',chunksize=100000):
    chunk=pd.concat([tail,chunk],ignore_index=True)
    mask=np.logical_and.reduce([chunk[c]==chunk[c].iloc[-1] for c in cols_key])
    tail=chunk.loc[mask].copy()
    for key,v in chunk.loc[~mask].groupby(cols_key,sort=False):rows.append(check(key,v))
for key,v in tail.groupby(cols_key,sort=False):rows.append(check(key,v))
result=pd.DataFrame(rows,columns=cols_key+['n','errore_saldi','pre_quotazione','senza_data','aperture_controverse','senza_barra','acquisti_oltre','vendite_oltre'])
assert result.set_index(cols_key).sort_index().index.equals(tot.index)
export(result,R/'conto_audit.csv.gz')
print(result.query("scenario=='base' and versione=='EQ17'").groupby(['strategia',result.j.eq(90)]).agg({'n':'sum','errore_saldi':'max','pre_quotazione':'sum','senza_data':'sum','aperture_controverse':'sum','senza_barra':'sum','acquisti_oltre':'sum','vendite_oltre':'sum'}).to_string())
