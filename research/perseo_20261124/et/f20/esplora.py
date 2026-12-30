"""Rapporto interattivo autonomo. Solo serie di portafoglio mensili e misure aggregate."""
import json,sys
from pathlib import Path
import pandas as pd,numpy as np
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('f20/risultati')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('out/Perseo_F20.html')
def load(tag):return json.loads(pd.read_csv(root/(tag+'.csv')).to_json(orient='records',double_precision=10))
q=load('quadro');g=load('panieri')
m=sum((load('mensili_'+s) for s in ('c1','c2','s1','s2')),[])
for r in q:
    z=[v[r['regola']] for v in m if v['area']==r['area'] and v['scenario']==r['scenario']]
    assert len(z)==82 and abs(10000*np.prod(1+np.array(z)/100)-r['finale'])<.002
s=Path('f20/vista.html').read_text()
assert s.count('__RISULTATI__')==1
out.write_text(s.replace('__RISULTATI__',json.dumps([q,g,m,load('dipendenza'),[v for v in load('decisioni') if v['origine']=='conto']],separators=(',',':'),allow_nan=False)))
