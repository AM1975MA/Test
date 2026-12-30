"""Rapporto interattivo autonomo. Solo serie di portafoglio mensili e misure aggregate."""
import json,sys
from pathlib import Path
import pandas as pd,numpy as np
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('f23/risultati')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('out/Perseo_F23.html')
def load(tag):return json.loads(pd.read_csv(root/(tag+'.csv')).to_json(orient='records',double_precision=10))
q=load('quadro');g=load('stallo_panieri')
m=sum((load('mensili_'+s) for s in ('c1','c2','s1','s2')),[])

def dx(name):return load('../doppia/'+name)
q+=dx('costi')
bykey={(v['area'],v['scenario'],v['mese']):v['X'] for v in dx('mensili')}
for v in m:v['X']=bykey[v['area'],v['scenario'],v['mese']]
sx=[dict(v,regola='X') for v in dx('stallo') if v['regola']=='E']
for v in sx:g.append(dict(area=v['area'],scenario=v['scenario'],regola='X',**{k:v[k+'_30'] for k in ('stallo_ok','ordinari_ok','conserva','tutti')}))
for sc in ('c1','c2','s1','s2'):
    g.append(dict(area='Totale',scenario=sc,regola='X',**{k:sum(v[k+'_30'] for v in sx if v['scenario']==sc) for k in ('stallo_ok','ordinari_ok','conserva','tutti')}))
om=load('omissioni')
for v in sx:
    z=next(u for u in load('stallo') if u['area']==v['area'] and u['scenario']==v['scenario'] and u['regola']=='Z')
    om.append(dict(area=v['area'],scenario=v['scenario'],regola='X',base='Z',periodo='36',delta=v['r36']-z['r36'],senza3=v['senza3_36']))
for r in q:
    z=[v[r['regola']] for v in m if v['area']==r['area'] and v['scenario']==r['scenario']]
    assert len(z)==82 and abs(10000*np.prod(1+np.array(z)/100)-r['finale'])<.002
s=Path('f23/vista.html').read_text()
assert s.count('__RISULTATI__')==1
def sub(name):
    return [v for v in load(name) if v.get('stato','tutte')=='tutte' and str(v['periodo']) in ['82','36','ord']]
payload=[q,g,m,load('stallo')+sx,load('annuali')+dx('annuali'),sub('quote'),sub('errori'),sub('tempi'),sub('proposte'),om]
out.write_text(s.replace('__RISULTATI__',json.dumps(payload,separators=(',',':'),allow_nan=False)))
