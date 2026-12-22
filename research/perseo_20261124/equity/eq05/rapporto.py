from pathlib import Path
import pandas as pd,json
out=Path('eq05')
def read(s):return pd.read_csv(out/(s+'.csv'))
def values(data,cols):return json.loads(data[cols.split()].to_json(orient='values',double_precision=8))
co=read('conti');mo=read('mesi');de=read('decisioni')
src=(out/'template.html').read_text()
for key,rows in dict(ACC=values(co,'model scenario cagr dd sharpe sortino final y26 exposure orders'),
                     MO=values(mo,'model scenario month nav'),DE=values(de,'model plan a b wa wb cash'),
                     PATH=values(read('memoria'),'plan ticker T C M risk')).items():
    src=src.replace('__'+key+'__',json.dumps(rows,separators=(',',':'),allow_nan=False))
(out/'Perseo_EQ05.html').write_text(src)
