"""Rapporto autonomo per telefono e desktop. Nessuna risorsa remota richiesta."""
import pandas as pd,numpy as np,json,html
from pathlib import Path
H=Path(__file__).resolve().parent
def read(n):return pd.read_csv(H/n,float_precision='round_trip')
def data(a):return a.to_json(orient='records',double_precision=8,force_ascii=False)
a=read('sintesi.csv');g=read('griglia.csv')
nav=read('nav.csv.gz')
codes=['U0000','E0000','E4444','E0414','E0013']
curves={}
for m,h in nav.groupby('market'):
    y=h.set_index('date')[codes]
    j=np.unique(np.r_[np.arange(0,len(y),3),len(y)-1])
    curves[m]=dict(d=y.index[j].tolist(),v=(100*y/y.iloc[0]).iloc[j].round(2).values.tolist(),dd=(100*(y/y.cummax()-1)).iloc[j].round(3).values.tolist())
lay=pd.read_csv(H/'layer.csv',sep='|')
items=''.join('<details><summary>'+r[0]+' · '+r[1]+' — '+r[2]+'</summary><p>'+r[3]+'</p><p><b>Per riesaminare la scelta</b> · '+r[4]+'</p><small>'+r[5]+'</small></details>' for r in lay.values.tolist())
url='https://github.com/AM1975MA/Test/tree/bfd505f6447803f2c60690f52aaa824c5e6c64a0/research/perseo_20261124/et/et180'
page=(H/'modello.html').read_text()
ok=read('criteri.csv').query("ref=='U0000' and static and risk").rule.tolist()
page=page.replace('@@OK@@',json.dumps(ok))
for k,x in {'@@A@@':data(a),'@@G@@':data(g),'@@C@@':json.dumps(curves,separators=(',',':')),'@@V@@':data(read('verifiche.csv')),'@@L@@':items,'@@S@@':data(read('contributi.csv')),'@@B@@':url}.items():page=page.replace(k,x)
assert '@@' not in page and len(g)==1308 and len(lay)==15
(H.parent/'Perseo_ET180.html').write_text(page)
