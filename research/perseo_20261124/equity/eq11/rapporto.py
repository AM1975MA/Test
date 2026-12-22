from pathlib import Path
import pandas as pd
import json
O=Path('eq11')
def rows(n):return pd.read_csv(O/(n+'.csv'))
def encode(g):return json.loads(g.to_json(orient='records',double_precision=9))
data={'s':encode(rows('sintesi')),'c':encode(rows('confronti')),'p':encode(rows('fasi'))}
for (k,b,s),g in rows('mesi').groupby(['conto','modello','scenario']):
 assert len(g)==83
 data[k+b+s]=g.capitale.round(2).tolist()
html=(O/'template.html').read_text().replace('__DATA__',json.dumps(data,allow_nan=False,separators=(',',':')))
(O/'Perseo_EQ11.html').write_text(html)
