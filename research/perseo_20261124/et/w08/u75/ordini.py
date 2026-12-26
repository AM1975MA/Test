"""Verifica ordini del ramo U75 di U90, senza la successiva preferenza MOMENTUM_2020."""
from pathlib import Path
import numpy as np,pandas as pd,sys,warnings
warnings.filterwarnings('ignore',category=FutureWarning)
sys.path.insert(0,'et208/storia')
import donatore as d
B=Path('W08/u75')
P=Path('orig/Perseo_F29/frozen/project')
f=pd.read_csv(B/'segnali.csv.gz',parse_dates=['date','known'])
qa=[]
for m,bm in [('TR','IE00B5BMR087'),('USA','SPY'),('EU','SXR8.DE')]:
 env=dict(d.__dict__,BM=bm,D=B/'src',P=P)
 src=Path('et208/storia/donatore.py').read_text()
 exec(src[src.index('def combinato'):].replace("'TR'","'"+m+"'").replace('CODA_TR','CODA_'+m).replace('ORDINI_TR','ORDINI_'+m),env)
 z=f.query("market==@m and bps==15").set_index('date').rename(columns={'benchmark':'target_benchmark'})
 book=z[(z.target!=z.target.shift(1,fill_value=1))|(z.target_benchmark!=z.target_benchmark.shift(1,fill_value=0))][['known','target','target_benchmark']]
 nav,o=env['compute'](env['get'](),'U75',z,book)
 ref=env['orders']('U75')
 key=['date','kind','ticker']
 a=o[o.date<='2026-11-02'].sort_values(key).set_index(key)
 b=ref[ref.date<='2026-11-02'].sort_values(key).set_index(key)
 assert a.index.equals(b.index) and a.index.is_unique
 errs=[]
 for k in ['signed_notional','fee','price']:
  errs.append((a[k]-b[k]).abs().max())
  np.testing.assert_allclose(a[k],b[k],rtol=0,atol=1.e-6)
 qa.append([m,len(a),len(b),*errs]);print(qa[-1],flush=True)
 a.to_csv(B/f'ordini_{m}.csv.gz',compression={'method':'gzip','mtime':0})
pd.DataFrame(qa,columns='area ordini riferimento errore_importo errore_costi errore_prezzo'.split()).to_csv(B/'riscontro.csv',index=False)
