import pandas as pd,numpy as np,json
from pathlib import Path
o=Path('eq12')
all={}
for tag in 'AC':
 d={}
 def read(n):return pd.read_csv(o/tag/(n+'.csv'))
 for n in ['sintesi','confronti','fasi']:d[n]=json.loads(read(n).to_json(orient='records',double_precision=8))
 for (a,b,c),z in read('mesi').groupby(['conto','modello','scenario']):
  assert len(z)==83
  d[a+b+c]=z.capitale.round(2).tolist()
 all[tag]=d
(o/'Perseo_EQ12.html').write_text((o/'template.html').read_text().replace('DATI_EQ12',json.dumps(all,allow_nan=False,separators=(',',':'))))
