from pathlib import Path
import pandas as pd,numpy as np,json
P=Path('f23tr');V=Path('simtr')
def load(name):return json.loads(pd.read_csv(P/'risultati'/(name+'.csv')).to_json(orient='records',double_precision=10))
payload={x:load(x) for x in ('annuali','risultati','copertura','mensili','criteri')}
data=payload['curve']={}
for s in ('c1','c2','s1','s2'):
    with np.load(V/(s+'.npz')) as z:
        payload['giorni']=np.datetime_as_string(z['days'],unit='D').tolist()
        payload['mo']=z['mo'].tolist()
        data[s]={k:z[k].round(5).tolist() for k in ('g','gL','E','EL','X','XL')}
    nomi=pd.read_csv(V/(s+'_nomi.csv'))
    ref=pd.read_csv(V/(s+'_copertura_ETF.csv')).set_index('id')
    entries=nomi[nomi.proposto!=nomi.scelto]
    data[s]['piani']=[[r.data,ref.symbol[r.proposto],ref.symbol[r.scelto],r.idonei] for r in entries.itertuples()]
template=(P/'vista.html').read_text()
assert template.count('__DATI__')==1
Path('out').mkdir(exist_ok=True)
Path('out/Perseo_F23_TR.html').write_text(template.replace('__DATI__',json.dumps(payload,separators=(',',':'),allow_nan=False).replace('</','<\\/')))
