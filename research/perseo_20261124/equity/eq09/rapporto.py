from simula import *
import json
s=pd.read_csv(out/'sintesi.csv')
d={'rows':json.loads(s.to_json(orient='records',double_precision=9))}
for area in areas:
    x=pd.read_csv(out/('mesi_'+area+'.csv'))
    u=pd.read_csv(out/('piani_'+area+'.csv'))
    d[area]={sc:{v:[10000]+list(g.nav.round(2)) for v,g in sub.groupby('model')} for sc,sub in x.groupby('scenario')}
    d[area]['piani']=json.loads(u.to_json(orient='records'))
page=(out/'template.html').read_text().replace('__PLAN__','https://github.com/AM1975MA/Test/blob/38811275e5dc8c764902fac6dc3b78cf0e0e3579/research/perseo_20261124/equity/eq09/PIANO.md').replace('__DATA__','https://github.com/AM1975MA/Test/blob/bddb2eb2ff12b8526b9949f07c10ed3732a15fdd/research/perseo_20261124/equity/eq09/sintesi.csv').replace('__JSON__',json.dumps(d,separators=(',',':'),allow_nan=False))
(out/'Perseo_EQ09.html').write_text(page)
