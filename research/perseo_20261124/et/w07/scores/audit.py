from modello import *
from paths19 import PANELS
from pathlib import Path
src=Path('training19.py').read_text();exec(src[src.index('def mature('):src.index('def weights(')].replace('pd.read_pickle','load'))
MKT=['TR','EU','USA'];rows=[]
for m in MKT:
 p=panels(m);MKT=[m]
 for typ,df in p.items():
  for y in range(2019,2027):
   d=Path(f'results/fits/{m}_{y}')
   a=json.loads((d/'DONE.json').read_text());h=21 if typ=='RETURN' else 63
   t=mature(df,y,typ)
   if a.get('unavailable'):assert t.signal_date.nunique()<12;continue
   b=a[typ];sha=hashlib.sha256(t[KEYS].to_csv(index=False).encode()).hexdigest()
   same=sha==b['keys_sha']
   assert t.mature_after_grace.max()<pd.Timestamp(y,1,1) and t[f'exit_date_{h}'].max()<pd.Timestamp(y,1,1)
   rows.append([m,y,typ,len(t),b['rows'],t[f'exit_date_{h}'].max(),t.mature_after_grace.max(),same])
   print(rows[-1],flush=True)
pd.DataFrame(rows,columns='area anno fit n rif ultima_uscita ultima_grazia stesse_chiavi'.split()).to_csv(P/'maturazione.csv',index=False)
