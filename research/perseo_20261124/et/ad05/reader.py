"""Generate the stand-alone Italian HTML reader from saved outputs only."""
from pathlib import Path
import pandas as pd,json
def read(n):return pd.read_csv('out/'+n+'.csv')
def records(f):return json.loads(f.to_json(orient='records',double_precision=10))
a=pd.concat([read('accounts'),read('reentry_accounts')])
data={}
for m in ['USA','EU','TR']:
    def select(n):
        f=read(n)
        return f[f.market==m]
    s=select("metrics").query('scope=="daily" and model=="Percorso"')
    d=select('distance').query('scope=="daily"')
    f=a[(a.market==m)&(a.year>=2022)&a.rule.isin(['UNICA','E14','Live','Pari','Rientro','Cinque','SoloValore'])]
    eps=select('reentry_episodes')
    risk=select('risk_plans')
    data[m]=dict(cover=records(select("coverage"))[0],forecast=records(s[['target','pred','actual','loss']]),
        auc=records(d[['endpoint','score','auc']]),accounts=records(f[['year','rule','scenario','cagr','mdd','orders']]),
        episodes=records(eps),positive=int(risk.profit.sum()),useful=int(risk.earned.sum()),returned=int(risk.returned.sum()),plans=len(risk))
html=Path('reader.template').read_text().replace('DATA_JSON',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False))
Path('Perseo_AD05_Recupero.html').write_text(html)
