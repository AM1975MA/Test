from pathlib import Path
import pandas as pd,numpy as np,json
P=Path('f26');V=Path('sim26')
def load(name):return json.loads(pd.read_csv(P/'risultati'/(name+'.csv')).to_json(orient='records',double_precision=10))
payload={x:load(x) for x in ('anni','conti','panieri','decisioni','segnale')}
payload['mesi']=[row for s in ('c1','c2','s1','s2') for row in load('mensili_'+s)]
payload.update(curve={},giorni={},mo={})
for m in ('TR','USA','EU'):
    with np.load(f'sim8/{m}_mercato.npz') as e:
        payload['giorni'][m]=np.datetime_as_string(e['days'],unit='D').tolist()
        payload['mo'][m]=e['mo'].tolist()
    data=payload['curve'][m]={}
    with np.load(V/m/'FULL_conti.npz') as z:
        for s in ('c1','c2','s1','s2'):
            data[s]={k:z[s+'_'+k].round(5).tolist() for k in 'OZLABCDEF'}
            with np.load(V/m/'FULL_extra.npz') as z2:data[s].update({k:z2[s+'_'+k].round(5).tolist() for k in 'RX'+('JK' if m=='TR' and s=='c2' else '')})
template=(P/'vista.html').read_text()
assert template.count('__DATI__')==1
Path('out').mkdir(exist_ok=True)
Path('out/Perseo_F26.html').write_text(template.replace('__DATI__',json.dumps(payload,separators=(',',':'),allow_nan=False).replace('</','<\\/')))
