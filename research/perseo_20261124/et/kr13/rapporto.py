"""Create the self-contained, private research dashboard."""
from pathlib import Path
import pandas as pd,numpy as np,json
D=Path('private');O=Path('out')
def records(x):return json.loads(pd.read_csv(O/(x+'.csv')).to_json(orient='records',double_precision=8))
data={k:records(k) for k in ('conti','direzione','frequenza','stabilita')}
data['line']={};data['days']={}
for m in ['TR','USA','EU']:
    raw=pd.read_parquet(D/(m+'_nav.parquet')).query("data>='2024-07-01'").sort_values('data')
    data['days'][m]=sorted(raw.data.dt.strftime('%Y-%m-%d').unique())
    for key,u in raw.groupby(['area','base','scenario','regola']):
        assert len(u)==len(data['days'][m])
        data['line']['-'.join(key)]=np.round(u.nav.to_numpy(),2).tolist()
data['alerts']={m:u.loc[u.K<0,'mese'].to_list() for m,u in pd.read_csv(D/'calendario.csv').groupby('area')}
src=Path('pagina.html').read_text()
Path('Perseo_KR18.html').write_text(src.replace('/*JSON*/',json.dumps(data,separators=(',',':'),allow_nan=False)))
