"""Verifica degli archivi privati, controlli delle tarature e confronti descrittivi dopo W24B."""
from statistica import *
assert __debug__
df=read('esecuzione')
comparisons=[]
for (area,kind,sc),s in scope(df).groupby(['area','ambito','scenario']):
 a=s.set_index(['metodo','gruppo']).select_dtypes('number').sort_index()
 for x,y in [('XB','D_I'),('D_I','R'),('XB','R'),('XB','P')]:
  u=a.loc[x]-a.loc[y]
  comparisons.append([area,kind,sc,x,y,*u[['CAGR','maxDD','senza2026','costi','ordini','saldo']].median(),(u.CAGR>1.e-8).sum(),(u.maxDD>1.e-8).sum()])
save(comparisons,'incroci','area ambito scenario variante riferimento delta deltaDD senza2026 deltaCosti deltaOrdini deltaSaldo meglio difende')
tokens=0;prefix=0;n=0;band_days=0;changes=0;dec=0
for g in gs:
 for m in areas:
  with np.load(p/f'{g}_{m}.npz') as ar,np.load(p/f'ex_{g}_{m}.npz') as ex:
   d=pd.DatetimeIndex(ar['dates']);start=int(ar['start']);init=int(ar['init'])
   dates=np.flatnonzero(~d.to_period('M').duplicated())
   assert start==dates[48] and (dates[48:82]-ar['cuts']).min()>=18
   prefix+=int(ar['n_pref'])
   picks=ar['chosen']
   for j in range(7):
    curves=np.array([ar['past_D']]+[ar['past_L%02d_%d'%(j+8,i)] for i in range(1,4 if j in [4,5] else 3)])
    for i,cut in enumerate(ar['cuts']):
     a=curves[:,:cut-init+1]
     merit=a[:,-1]*(a/np.maximum.accumulate(a,axis=1)).min(1)
     pick=merit.argmax() if merit.max()>np.exp(.02)*merit[0] else 0
     assert pick==picks[i,j];tokens+=1
   for x,y in [('XB','XD101_I'),('DB','D_I')]:
    ids=ar[y+'_ids'];w=ar[y+'_w'];b=ex[x+'_w']
    last={}
    for i in range(len(w)):
     cur=dict(zip(ids[i],w[i]))
     if len(cur)==2 and cur.keys()==last.keys() and sum(cur.values())+1.e-12>=sum(last.values()) and max(abs(last[k]-cur[k]) for k in cur)<.05:
      cur=last
     expected=np.array([cur[k] for k in ids[i]])
     if len(cur)==2:assert np.max(abs(expected-b[i]))<1.e-12
     else:assert np.allclose(b[i],w[i],atol=1.e-12,rtol=0.)
     if sum(w[i])+1.e-12<sum(last.values()):dec+=1;assert np.array_equal(b[i],w[i])
     assert sum(b[i])<=sum(w[i])+1.e-12
     last=dict(zip(ids[i],b[i]));band_days+=1
     changes+=int(max(abs(b[i]-w[i]))>1.e-10)
   for k in ['R','P','D_I','XD101_I']:
    for sc in ['', '_ritardo','_costi','_severo']:
     for suff in ['', '_ord']:np.testing.assert_array_equal(ar[k+sc+suff],ex[k+sc+suff])
     n+=1
assert tokens==22134 and n==1488
print('Scelte ricalcolate su prefissi interni',tokens,'verifiche per troncamento conto',prefix)
print('W24B, serie di saldi e ordini uguali a W24',n)
print('W24B, applicazioni giornaliere DB e XB',band_days,'differenze',changes,'riduzioni rispettate',dec)
print('W24 e W24B',5208+3348,'esecuzioni inclusi',n,'controlli ripetuti')
