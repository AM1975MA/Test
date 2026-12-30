"""Rapporto interattivo autonomo. Solo serie di portafoglio mensili e misure aggregate."""
import json,sys
from pathlib import Path
import pandas as pd,numpy as np
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('f22/risultati')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('out/Perseo_F22.html')
def load(tag):return json.loads(pd.read_csv(root/(tag+'.csv')).to_json(orient='records',double_precision=10))
q=load('quadro');g=load('stallo_panieri')
m=sum((load('mensili_'+s) for s in ('c1','c2','s1','s2')),[])
def ext(tag):
    return json.loads(pd.read_csv(root.parent/'contrasto'/(tag+'.csv')).to_json(orient='records',double_precision=10))
i=ext('quadro');q+=i;g+=ext('panieri')
v={(r['area'],r['scenario'],r['mese']):r['I'] for r in ext('mensili')}
for r in m:r['I']=v[r['area'],r['scenario'],r['mese']]
for r in q:
    z=[v[r['regola']] for v in m if v['area']==r['area'] and v['scenario']==r['scenario']]
    assert len(z)==82 and abs(10000*np.prod(1+np.array(z)/100)-r['finale'])<.002
s=Path('f22/vista.html').read_text()
assert s.count('__RISULTATI__')==1
def calm(n):return [r for m0 in ('TR','USA','EU') for r in load(n+'_'+m0) if r['stato']=='calma' and not r['distanti'] and str(r['periodo']) in ('82','36')]
out.write_text(s.replace('__RISULTATI__',json.dumps([q,g,m,load('stallo')+i,calm('frazioni')+[r for r in ext('frazioni') if r['stato']=='calma'],calm('comuni')+ext('comuni'),load('annuali')+ext('annuali')],separators=(',',':'),allow_nan=False)))
