"""Diagnosi successive sul contributo della difesa, ampiezza dell'universo e concentrazione degli episodi."""
import numpy as np,pandas as pd
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def run():
 rows=[];items=[]
 for m in ['USA','EU','TR']:
  a=np.load(root/f'tmp187/conti_{m}.npz');t=np.load(root/f'tempo187/conti_{m}.npz')
  s=np.load(root/f'tmp187/iso_{m}.npz');p=np.load(root/f'tmp187/pred_{m}.npz')
  assert np.array_equal(a['r'],t['r'])
  rs=a['r'][:-1]
  assert t['regole'].tolist()==['O_7','P_7','PO_7']
  if m=='TR':
   assert np.array_equal(t['nav'][-1,0],t['nav'][-1,2])
   assert np.array_equal(t['nav'][-1,1],a['nav'][-1,0])
  for i,key in enumerate(['O_7','P_7','PO_7','PO_7']):
   j=min(i,2);control='O_7' if i==3 else 'DIN';b=t['y'][:,0] if i==3 else a['y'][:,0]
   for tag,ix in [(0,slice(90)),(40,slice(30)),(60,slice(30,60)),(80,slice(60,90)),(100,[-1])]:
    c=t['y'][ix,j];d=b[ix];u=a['unica'][ix]
    z=(c[:,:,10]-u[:,:,10]);ok=(z<=.010000000001).all(1)
    for k,sc in enumerate(t['scenari']):
     v=c[:,k,9]-d[:,k,9]
     rows.append([m,tag,len(c),key,control,sc,np.median(c[:,k,9]),np.median(d[:,k,9]),np.median(c[:,k,9])-np.median(d[:,k,9]),np.median(v),(v>1.e-12).sum(),(v< -1.e-12).sum(),(v>=.01).sum(),(ok&(v>=.01)).sum(),ok.sum(),np.quantile(c[:,k,10],.90),np.quantile(u[:,k,10],.90),np.median(z[:,k]),np.median(c[:,k,11]-d[:,k,11])])
  ret=s['ret'][rs];r=p['flag'][rs]
  for i,key in enumerate(a['regole']):
   if key not in ('R','RP','P'):continue
   alarm=r[:,i]<0;beg=alarm&(ret[:,:,0]<=-.03)
   for label,sel in [('persistente',beg&(ret[:,:,1]<=-.03)),('recupero_integrale',beg&(ret[:,:,1]>=0))]:
    for group,mask in [('tutte',np.ones_like(s['h'],bool)),('brevi',s['h']-s['k']<5),('cinque',s['h']-s['k']==5)]:
     loc=sel&mask;v=s['vals'][rs,: ,0,0][loc]
     items.append([m,key,label,group,loc.sum(),loc.any(0).sum(),loc.sum(0).max(),np.isfinite(v).sum(),(v>1.e-12).sum(),np.nanmean(v) if np.isfinite(v).any() else np.nan])
 for name,ls,cols in [('taglie',rows,'area taglia conti modello riferimento scenario cagr cagrBase diffMed medDiff vince perde oltreUno oltreUnoConLimite entro4 dd90 dd90_UNICA medDeltaDD_UNICA medDeltaOrdini'),('durata',items,'area filtro tipo durata casi date massimoData valutabili utili logNetto')]:
  pd.DataFrame(ls,columns=cols.split()).to_csv(root/f'et187/{name}.csv',index=False,float_format='%.13g')
if __name__=='__main__':run()
