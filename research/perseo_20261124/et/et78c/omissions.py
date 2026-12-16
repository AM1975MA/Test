"""ET78C. Full base-case reruns. Delete interventions, never realized returns."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'et76'))
from ledger import C,M,inputs,book,pool,rd,old
import numpy as np
import pandas as pd
import gzip

def pack(df,name):
    b=gzip.compress(df.to_csv(index=False,float_format='%.17g').encode(),compresslevel=6,mtime=0)
    if len(b)>495000:
        h=len(df)//2
        pack(df.iloc[:h],name+'_a')
        pack(df.iloc[h:],name+'_b')
    else:
        (here/'tables'/f'{name}.csv.gz').write_bytes(b)

def calc(job):
    m,omit=job
    _,_,z,_=inputs(m)
    sel=np.flatnonzero(z.MARGINE&~z.month.isin(omit))
    x=book(m,sel)
    key=m+'_'+('_'.join(omit) if omit else 'all')
    meta=dict(market=m,code=key,excluded='|'.join(omit),removed=len(omit),active=len(sel),
              terminal=x.nav[-1],**C.stats(x))
    return meta,x.nav,C.fills(x).drop(columns='price').assign(code=key)

def run():
    info=rd('accounts').query('year==2022 and scenario=="base"').set_index(['market','rule'])
    rows=[]
    for m in M:
        c,_,z,_=inputs(m)
        selected=z.month[z.MARGINE].tolist()
        with pool(3) as executor:
            a=list(executor.map(calc,[(m,[])]+[(m,[s]) for s in selected]))
        ref=info.loc[(m,'MARGINE')]
        assert abs(a[0][0]['terminal']-ref.end_nav)<2e-6
        assert abs(a[0][0]['cagr']-ref.cagr)<1.e-10
        assert abs(a[0][0]['mdd']-ref.mdd)<1.e-10
        assert all(r[0]['error']<2e-6 for r in a)
        pick=sorted(a[1:],key=lambda t:t[0]['terminal'])[:3]
        a.append(calc((m,[v[0]['excluded'] for v in pick])))
        for d,_,_ in a:
            d['delta_E14_pp']=(d['cagr']-info.loc[(m,'E14')].cagr)*100
            d['cost_of_removal_pp']=(ref.cagr-d['cagr'])*100
            rows.append(d)
        pack(pd.DataFrame(dict(date=c.days,**{d['code']:v for d,v,_ in a})),'nav_'+m)
        pack(pd.concat([f for _,_,f in a],ignore_index=True),'orders_'+m)
        print(m,len(selected),a[0][0]['delta_E14_pp'],pick[0][0]['excluded'],pick[0][0]['delta_E14_pp'],a[-1][0]['excluded'],a[-1][0]['delta_E14_pp'],flush=True)
    pd.DataFrame(rows).to_csv(here/'out'/'omissions.csv',index=False,float_format='%.17g')

if __name__=='__main__': run()
