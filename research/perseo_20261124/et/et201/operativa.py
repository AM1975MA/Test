"""Distingue la capienza del modello dai volumi osservati a posteriori."""
from analisi import *
def main():
 a=pd.read_csv(O/'confronti.csv')
 z=pd.read_csv(O/'audit_soglie.csv');keys=['conto','variante','modello','riferimento','gruppo']
 both=a.merge(z,on=keys,validate='1:1');assert len(both)==80
 for n in set(a)&set(z)-set(keys):
  np.testing.assert_allclose(both[n+'_x'],both[n+'_y'],rtol=0,atol=2e-10)
 print('Soglie verificate',len(both))
 u=np.load('tmp/prices_TR.npz');tick=u['tickers'];d=pd.DatetimeIndex(u['dates'])
 p=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[tick[:-2]]
 y=np.load(T/'olc.npz');loc=np.full(len(tick),-1,int);loc[y['ids']]=np.arange(len(y['ids']))
 op,low,high,close,volume,div,split,obs=np.moveaxis(y['raw'],2,0)
 valid=(obs==1)&(volume>0)&(low>0)&(high>=low)&(close>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
 hist=pd.DataFrame(np.where(valid,volume,0)).rolling(20).median().shift().fillna(0).to_numpy()
 log=[];rows=[]
 for n in ['L','P']:
  data=np.load(T/f'{n}.npz');si=data['sizes'];off=np.r_[0,np.cumsum(si.ravel())];f=data['fills'];info=data['info'];nav=data['nav'];dd=data['credit']
  for h,b,s in np.ndindex(3,3,4):
   j=90+h*91;i=np.ravel_multi_index((j,b,s),si.shape);r=f[off[i]:off[i+1]]
   k=r['day'].astype(int);ii=r['id'].astype(int);x=loc[ii];v=r['qty'];sell=v<0
   assert (x>=0).all() and valid[k,x].all()
   vol=volume[k,x];med=hist[k,x]
   slots,inv=np.unique(k*volume.shape[1]+x,return_inverse=True)
   pressure=np.bincount(inv,weights=abs(v))/volume.ravel()[slots]
   stress=-v>.05*med+1.e-7
   cost=abs(v*r['price'])*.005*stress if n=='P' else np.zeros(len(r))
   debut=pd.to_datetime(p.listing_first_date.iloc[ii],errors='coerce')
   before=(debut.to_numpy()>d[k]).sum()
   I=info[j,b,s]
   rows.append([n,variants[h],mod[b],sc[s],len(r),len(np.unique(ii)),len(slots),sum(pressure>.10+1.e-9),sum(pressure>1+1.e-9),max(pressure),sum(~sell),sum(sell),sum(stress),sum(stress&r['stop'].astype(bool)),cost.sum(),I[6],int(I[8]),int(I[9]),nav[j,b,s,-1],dd[j,b,s,-1],debut.isna().sum(),before])
   if s==0:
    for t in range(len(r)):
     log.append([n,variants[h],mod[b],d[k[t]].date(),tick[ii[t]],p.iloc[ii[t]].symbol,int(v[t]),r['price'][t],int(r['stop'][t]),r['fee'][t],vol[t],med[t],pressure[inv[t]],cost[t]])
 export('esecuzione',rows,'conto variante modello scenario eseguiti isin casi oltre10 oltre100 punta acquisti vendite venditeOltre5 stopOltre5 sovraccosto cassa tagli rinvii patrimonio distribuzioni dataListinoAssente primaListino')
 export('ordini_storici',log,'conto variante modello data isin simbolo quantita prezzo stop costi volume medianaPrecedente pressioneGiorno sovraccosto',T)
if __name__=='__main__':main()
