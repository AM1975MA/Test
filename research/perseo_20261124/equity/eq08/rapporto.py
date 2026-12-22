from misure import *
import json
s=pd.read_csv(out/'sintesi.csv')
d={'rows':json.loads(s.to_json(orient='records',double_precision=9))}
for area in areas:
    x=pd.read_csv(out/('mesi_'+area+'.csv'))
    u=pd.read_csv(out/('piani_'+area+'.csv'))
    d[area]={sc:{v:[10000]+list(g.nav.round(2)) for v,g in sub.groupby('model')} for sc,sub in x.groupby('scenario')}
    d[area]['piani']={v:json.loads(g[['plan','a','b','wa','wb']].to_json(orient='values')) for v,g in u.groupby('model')}
page=(out/'template.html').read_text().replace('__PLAN__','https://github.com/AM1975MA/Test/blob/9d54684d3a7c2d76025dcc0cf711dcf5c1284f51/research/perseo_20261124/equity/eq08/PIANO.md').replace('__DATA__','https://github.com/AM1975MA/Test/blob/02e0a6b3df205d8bddf6c9b72470c8ed560aacae/research/perseo_20261124/equity/eq08/sintesi.csv').replace('__JSON__',json.dumps(d,separators=(',',':'),allow_nan=False))
(out/'Perseo_EQ08.html').write_text(page)
