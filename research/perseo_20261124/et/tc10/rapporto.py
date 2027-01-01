from pathlib import Path
import pandas as pd,numpy as np,json
R=Path("tc10/out")
def get(k):return pd.read_csv(R/(k+".csv"))
z=get('conti');pre=get('calendario');p=get('mesi');p=p[p.metodo.isin(['Z','I150','PC','A','B','C','F','CF','CFB','CA','CB','FA','C5','CFA','VA','V'])]
q=z[z.metodo.isin(p.metodo.unique())][['area','avvio','scenario','metodo','saldo','ordinari','forti','top3','dd','stallo','spese','ordini','cagr_pct','preservati','n_forti','H','nH']]
def rows(g):return json.loads(g.to_json(orient='records',double_precision=8))
data={'s':rows(q),'p':rows(pre),'m':{}}
for (a,y,sc),g in p.groupby(['area','avvio','scenario']):
    d=g.pivot(index='mese',columns='metodo',values='r_pct')
    data['m'][a+str(y)+sc]=dict(t=d.index.tolist(),**{k:d[k].round(8).tolist() for k in d})
out=Path('/mnt/data/TC10/Perseo_TC10.html')
out.write_text(Path('tc10/modello.html').read_text().replace('DATI_JSON',json.dumps(data,separators=(',',':'),allow_nan=False)))
