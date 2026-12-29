"""Sintesi dei due blocchi. Le sole regole b, m, s e p sono nuove nel supplemento."""
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
out=Path('f18')
for tab in ['quadro','panieri','annuali','dipendenza','mensili_c1','fattori']:
    def read(b):return pd.read_csv(out/b/'risultati'/(tab+'.csv'))
    u,a=read(''),read('comparabili')
    if 'regola' in u:
        loc=['area','scenario','regola']+[x for x in ('base','periodo','anno') if x in u]
        v=a[a.regola.isin(list('BMSP'))].copy()
        p=u.set_index(loc)
        for k in ('ord22','ord47','forti','CAGR','MaxDD','costo22','costo82','rapporto_Z'):
            if tab=='quadro':v['d_'+k]=v[k]-p.loc[v.set_index(loc).index,k].values
        v.regola=v.regola.str.lower()
        z=pd.concat([u,v],ignore_index=True)
    elif tab.startswith('mensili'):
        for k in 'LEZg':np.testing.assert_array_equal(u[k],a[k])
        z=u.copy()
        for k in 'BMSP':z[k.lower()]=a[k]
    else:
        z=pd.concat([u.assign(blocco='principale'),a.assign(blocco='comparabili')])
    z.to_csv(out/('insieme_'+tab+'.csv'),index=False,float_format='%.10g')
d=pd.read_csv(out/'insieme_panieri.csv')
d.groupby(['scenario','base','regola'])[['migliori','forti','numero','salvi','obiettivi','costi','tutti']].sum().reset_index().to_csv(out/'panieri90.csv',index=False)
df=pd.read_csv(out/'insieme_quadro.csv').query("scenario=='c1' and area=='TR'")
print(df[['regola','ord22','ord47','tutti23','rapporto_Z','sopra10','CAGR','MaxDD','euro_o_usd22','criteri_Z']].round(4).to_string(index=False))
