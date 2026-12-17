"""Form the two slots from forecast records only. Run from et/."""
import pandas as pd
from pathlib import Path
src=Path('et119/out')
out=Path('et121b/out')
out.mkdir(exist_ok=True)
def load(prefix):
    return pd.concat([pd.read_csv(x,float_precision="round_trip") for x in sorted(src.glob(prefix+'_*.csv.gz'))],ignore_index=True)
key=['market','date']
def build():
    f=load('forecast')
    assert not f.duplicated(key+['ticker']).any() and len(f)==120814
    a=f[f.rep & f.ok & (f.rep_vol>0) & f.sign.notna() & f.p.notna()].copy()
    a['O']=a.position
    a['P']=-a.p
    a['V']=a.rep_vol
    a['S']=-a.sign
    assert a.groupby(key).size().min()>=10 and a.groupby(key).ngroups==174
    rows=[]
    for rose in 'OPV':
        pool=a.sort_values(key+[rose,'position','ticker']).groupby(key).head(10).copy()
        pool['rank10']=pool.groupby(key).cumcount()+1
        for selector in 'OPS':
            b=pool.sort_values(key+[selector,'position','ticker']).groupby(key).head(2).copy()
            b['slot']=b.groupby(key).cumcount()+1
            rows.append(b[key+['ticker','slot','rank10']].assign(rose=rose,selector=selector))
    r=pd.concat(rows)
    assert len(r)==3132 and not r.duplicated(key+['rose','selector','ticker']).any()
    r.to_csv(out/'choices.csv',index=False)
if __name__=='__main__':build()
