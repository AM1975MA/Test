"""Incrocio completo 2x2 di identità attive e gestione a 50% per posto. Controllo a posteriori."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W21'))
from layers21 import *
dst=root/'W25/privato'
def one(g):
 rows=[]
 for m in M:
  with np.load(dst/f'dist_{g}.npz') as ar:conto.carica(m)['dist']=ar[m]
  with np.load(dst/f'conti_{g}_{m}.npz') as a:
   d=pd.DatetimeIndex(a['dates']);start=int(a['start']);end=len(d)-1;mo=a['mo']
   raw={};out={}
   for t in ['R','D']:
    raw[t]=[np.pad(a[t+'_'+j],[(start,1)]+[(0,0)]*(a[t+'_'+j].ndim-1)) for j in ['ids','w','mode','br','cap','shock','gate']]
   for sc in ['base','ritardo']:
    for n,h,key in [('D','R','DP'),('R','R','RP'),('D','D','DG'),('R','D','RG')]:
     plan=(raw[n][0],.5*(raw[n][1]>0),*raw[h][2:])
     v,f,lim,er,cash=run(m,plan,start,end,sc,True)
     assert U[f'{g}_{m}_B'][f['id']].all()
     if key!='RG':
      np.testing.assert_array_equal(v,a[key+'_'+sc]);np.testing.assert_array_equal(f,a[key+'_'+sc+'_ord'])
     else:out[sc]=v;out[sc+'_ord']=f
     for lab,i,j in [('totale',0,34),('pre26',0,24),('2024',0,12),('2025',12,24),('2026',24,34)]:
      yr=(d[start+mo[j]]-d[start+mo[i]]).days/365.2425
      rows.append([g,m,sc,key,lab,100*((v[mo[j]]/v[mo[i]])**(1/yr if j-i>12 else 1)-1),100*np.log(v[mo[j]]/v[mo[i]]),er])
   np.savez_compressed(dst/f'RG_{g}_{m}.npz',**out)
 return rows
if __name__=='__main__':
 C.raw={m:C.pre(m) for m in M}
 with mp.get_context('fork').Pool(4) as pool:rs=pool.map(one,groups,chunksize=1)
 f=pd.DataFrame(sum(rs,[]),columns='g area sc k periodo rendimento log errore'.split())
 f.to_csv(dst/'incrocio.csv',index=False)
 f['insieme']=np.where(f.g=='FULL','intero','panieri')
 rows=[]
 for key,z in f.groupby(['area','insieme','sc','periodo']):
  a=z.pivot(index='g',columns='k',values='rendimento');b=z.pivot(index='g',columns='k',values='log')
  for u,v in [('DP','RP'),('DG','RG'),('DG','DP'),('RG','RP')]:
   delta=a[u]-a[v];rows.append([*key,u,v,a[u].median(),a[v].median(),delta.median(),sum(delta>1e-8),(b[u]-b[v]).mean()])
 q=pd.DataFrame(rows,columns='area insieme sc periodo k controllo candidato riferimento delta vittorie media_log'.split())
 q.to_csv(root/'W25/riepiloghi/incrocio.csv',index=False,float_format='%.10g')
 print(q.query("area=='TR' and insieme=='panieri' and periodo in ['pre26','2026']").round(3))
