from pathlib import Path
import pandas as pd,numpy as np,json
P=Path('f24');V=Path('sim24')
def load(name):return json.loads(pd.read_csv(P/'risultati'/(name+'.csv')).to_json(orient='records',double_precision=10))
payload={x:load(x) for x in ('anni','conti','panieri','decisioni','estremi')}
payload['mesi']=[row for s in ('c1','c2','s1','s2') for row in load('mensili_'+s)]
payload.update(curve={},giorni={},mo={})
for m in ('TR','USA','EU'):
    with np.load(f'sim8/{m}_mercato.npz') as e:
        payload['giorni'][m]=np.datetime_as_string(e['days'],unit='D').tolist()
        payload['mo'][m]=e['mo'].tolist()
    data=payload['curve'][m]={}
    with np.load(V/m/'FULL_conti.npz') as z,np.load(V/m/'FULL_R.npz') as q:
        for s in ('c1','c2','s1','s2'):
            data[s]={k:(q if k=='R' else z)[s+'_'+k].round(5).tolist() for k in 'OZABCDEgGR'}
            if m=='TR':
                with np.load(f'simtr/{s}.npz') as prev:data[s]['L']=prev['EL'].round(5).tolist()
template=(P/'vista.html').read_text()
assert template.count('__DATI__')==1
Path('out').mkdir(exist_ok=True)
Path('out/Perseo_F24.html').write_text(template.replace('__DATI__',json.dumps(payload,separators=(',',':'),allow_nan=False).replace('</','<\\/')))
