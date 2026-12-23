"""Optional ex post diagnostics against private OLC14 fitting archive. No score input to fitting."""
import pandas as pd,numpy as np,zipfile,io,json
from pathlib import Path
T=Path('tmp19')
z=zipfile.ZipFile(next((T/'ranklib').rglob("OLC14_Fitting_Risultati_20261101.zip")))
a=json.loads(z.read(next(n for n in z.namelist() if n.endswith('ORIGINAL_PARITY.json'))))
print(a['environment'])
out=[]
for m in ('EU','USA'):
 f=pd.read_csv(io.BytesIO(z.read(next(a for a in z.namelist() if a.endswith(m+'_FITTING_FRAME.csv.gz')))),compression='gzip',parse_dates=['signal_date'],float_precision='round_trip')
 for p in sorted(T.glob('rank'+m+'20??')):
  g=pd.read_pickle(p)
  if m=='USA':g=g.merge(pd.read_pickle(T/('rankNDCG'+p.name[-4:])),on=['signal_date','ticker'],validate='one_to_one')
  j=g.merge(f,on=['signal_date','ticker'],suffixes=['','_old'],validate='one_to_one')
  o=dict(area=m,anno=p.name[-4:],comuni=len(j))
  for col in ['ET','XGB','C','RETURN']:
   if m!='USA' and col=='RETURN':continue
   keys=['C21','C42','C63'] if col=='C' else ['RETURN'] if col=='RETURN' else ['C21_'+col,'C42_'+col,'C63_'+col]
   delta=np.stack([(j[k]-j[k+'_old']).abs().to_numpy() for k in keys],axis=1)
   o[col+'_max']=np.nanmax(delta)
   o[col+'_cambi_oltre_1e_6']=int((delta>1e-6).sum())
  out.append(o)
df=pd.DataFrame(out)
print(df.to_string(index=False));df.to_csv('eq19/rank_diagnosi.csv',index=False)
