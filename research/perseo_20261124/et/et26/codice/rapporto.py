from base import *
import json
def read(n,df=False):
    a=pd.read_csv(RES/n)
    return a if df else json.loads(a.to_json(orient='records',double_precision=7))
lines=read('strumenti21.csv.gz',True)
peaks=read('strumenti_nulli.csv.gz',True)
panel={}
for (m,t),gp in lines.groupby(['market','ticker'],sort=False):
    panel.setdefault(m,{})[t]={'test':json.loads(gp.sort_values('test')[['n','mesi','Brier_pct','MSE_pct']].to_json(orient='values',double_precision=6))}
for (m,t),gp in peaks.groupby(['market','ticker'],sort=False):
    panel[m][t]['p']={r.pair:[r.lag,round(r.rho,5),round(r.nullo_stesso_lag,5)] for r in gp.itertuples()}
data=dict(panel=panel,cr=read('nulli.csv'),s=read('sintesi.csv'),b=read('bande.csv'),ic=read('ranking.csv'))
html=Path('codice/rapporto.html').read_text().replace('##DATI##',json.dumps(data,separators=(',',':'),allow_nan=False).replace('</','<\\/'))
(OUT.parent/'Perseo_ET26_ET27.html').write_text(html)
