from ciclo import *
import json
def load(s):
    return pd.read_csv(out/(s+'.csv'))
def values(x,keys):
    return json.loads(x[keys.split()].to_json(orient='values',double_precision=8))
d=np.load(tmp/'input.npz')
when=d['when']
detail=values(load('coppie'),'date model ticker T C M r21')
labels={str(dates[ix[u]].date()):[str(dates[j].date()) for j in when[when[:,0]==u,1]]+[str(dates[ix[u]-1].date())] for u in test}
acc=values(load('conti'),'model k bps cagr dd sharpe sortino y24 y25 y26 orders')
months=values(load('rendimenti'),'model k bps month net nav')
source=(out/'template.html').read_text()
for key,value in dict(DETAIL=detail,DAYS=labels,ACC=acc,MONTHS=months).items():
    source=source.replace('__'+key+'__',json.dumps(value,separators=(',',':'),allow_nan=False))
(out/'Perseo_EQ04.html').write_text(source)
