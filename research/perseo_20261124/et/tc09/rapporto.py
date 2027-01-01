from pathlib import Path
import pandas as pd,numpy as np,json
base=Path('tc09');d=base/'out'
def table(file):return pd.read_csv(d/f'{file}.csv').round(6).to_dict('records')
series={}
for m in ['TR','USA','EU']:
    with np.load(f'p09/{m}_conti.npz') as z,np.load(f'p09/{m}_piani.npz') as b:
        for yr in [2024,2020]:
            fx=z[f'fx{yr}'];dates=pd.DatetimeIndex(b['date'])[-len(fx):]
            series[m+str(yr)]={'date':dates.strftime('%d/%m/%Y').tolist()}
            for sc in ['c1','c2','s1','s2']:
                series[m+str(yr)][sc]={k:(z[f'{yr}_{sc}_{k}']/fx).round(2).tolist() for k in ['PC','Z','I150']}
data={'series':series,'rows':table('conti'),'phases':table('fasi')}
html=(base/'modello.html').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False))
Path('Perseo_TC09.html').write_text(html)
