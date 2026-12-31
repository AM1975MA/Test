from uscita import dati,P,Q
from pathlib import Path
import pandas as pd,numpy as np,json
def rec(f,base=P):
    return json.loads(pd.read_csv(base/(f+'.csv')).to_json(orient='records',double_precision=6))
data={k:rec(k) for k in ['g3','confronti','lati','liquidazione','annuali','soglie','soglie_y','soglie_liquidita','scomposizione','stress','allineati','qualita']}
f=pd.read_csv(Q/'uscite_mensili.csv')
data['warm']=[v for f in ('avvio','avvio_tr') for v in rec(f) if v['gruppo']=='FULL']
data['curve']={}
for m in ('TR','USA','EU'):
    d=dati(m)
    for k in ['Z','X','Y','C','I','D','ETF']:
        for sc in ('c1','c2','s1','s2'):
            v=d[k+'_'+sc]
            b=f[(f.area==m)&(f.regola==k)&(f.scenario==sc)]
            z={'nav':v[d['mo'][1:]].round(2).tolist(),'data':[str(t)[:10] for t in d['days'][d['mo'][1:]]]}
            for l in ['originale','1pct']:
                r=b[b.limite==l];assert len(r)==82
                for c in ('cassa','residuo_pct','diritti','residuo'):z[l+c]=r[c].round(3).tolist()
            data['curve'][m+k+sc]=z
html=Path('x1/scheda.html').read_text().replace('___DATA___',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('</','<\\/'))
Path('Perseo_X1_X2.html').write_text(html)
