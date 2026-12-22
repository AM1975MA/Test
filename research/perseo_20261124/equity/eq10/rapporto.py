from conti import *
import json
def rows(n):
 return pd.read_csv(O/(n+'.csv'))
def encode(g):return json.loads(g.to_json(orient='records',double_precision=9))
data={'s':encode(rows('sintesi').query("metodo=='apertura'")),'c':encode(rows('confronti').query("metodo=='apertura'")),'b':encode(rows('bande').query('blocco==6'))}
for (k,b,s),g in rows('mesi').query("metodo=='apertura'").groupby(['conto','modello','scenario']):
 data[k+b+s]=g.capitale.round(2).tolist()
html=(O/'template.html').read_text().replace('__DATA__',json.dumps(data,allow_nan=False,separators=(',',':')))
(O/'Perseo_EQ10.html').write_text(html)
