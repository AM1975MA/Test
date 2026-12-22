import pandas as pd,numpy as np,zipfile,io
Z=zipfile.ZipFile('inputs2/ETF/Perseo_ET201.zip')
Q=zipfile.ZipFile('raw/ETF/Perseo_Q_Ricerca_20261213.zip')
for m in ['TR','EU','USA']:
 def get(key):return np.load(io.BytesIO(Z.read('tmp201/'+key+'.npz')))
 r=get('riduzione_'+m);c=get('coppie_'+m+'_0');days=pd.DatetimeIndex(get('D2_'+m)['dates']);pdays=days[c['ix']];j=pd.DatetimeIndex(pd.read_csv('et172/train_'+m+'.csv').query('k==20').date)
 print(m,'date',sum(r['dates']==j),sum(j.isin(pdays)), j[~j.isin(pdays)],(r['dates']-j).days[:10],np.unique(r['mask'][:91,0].sum(1),return_counts=True))
 names=np.load(io.BytesIO(Q.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))['names']
 print(len(names),names[:3]);print('mask',r['mask'][90].all(),(r['mask'][:91,0:1]==r['mask'][:91]).all())
 print('d',j[:2],r['dates'][:2],pdays[pdays.year==2024][:2])
 print('couples',names[c['D'][90,pdays.get_indexer(j[:2]),:2].astype(int)])
