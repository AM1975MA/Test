from pathlib import Path
import sys,numpy as np,pandas as pd,json
sys.path.insert(0,'u19')
from scores19 import *
cm.setup=setup_top2
T=Path('tmp12')
def calcola(end):
 local=pd.concat([pd.read_csv(f,parse_dates=['signal_date']) for f in sorted(T.glob('U19_*.csv.gz'))],ignore_index=True)
 local=local[local.signal_date<=end]
 predictions={'LOCAL':local}
 keys=['market','signal_date','ticker']
 txt=Path('u19/scores19.py').read_text()
 from textwrap import dedent
 code=dedent(txt[txt.index('    labels=pd.concat'):txt.index('    pd.DataFrame(decisions).to_csv')])
 env={**globals(),**locals()};exec(code,env)
 return pd.concat(env['scored'],ignore_index=True)[keys+['score']],env['fits']
if __name__=='__main__':
 assert len(list(T.glob('U19_*csv.gz')))==18
 a,b=calcola('2026-11-02')
 z,_=calcola('2024-06-14')
 pd.testing.assert_frame_equal(z,a[a.signal_date<='2024-06-14'].reset_index(drop=True),check_exact=True)
 a.to_csv(T/'u19.csv.gz',index=False)
 pd.DataFrame([dict(anno=x['year'],ultimo=x['max_exit'],**x['groups'],prior=x['fallback']) for x in b]).to_csv('eq12/contesto.csv',index=False)
 print(a.groupby('market').signal_date.agg(['min','max','nunique']))
