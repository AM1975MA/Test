from pathlib import Path
import numpy as np,pandas as pd,sys,warnings,functools
from unittest.mock import patch
B=Path('W09');F=Path('orig/Perseo_F29/frozen');P=F/'project'
sys.path.insert(0,str(P/'u109'))
import prova as u, posizioni as po,selezione as s
warnings.filterwarnings('ignore',category=RuntimeWarning)
read=pd.read_csv
m=sys.argv[1]
real=u.frame
@functools.lru_cache(None)
def regen(name,cache,end):
 p=Path('rebuild')/(name+str(end.date())+'_gruppi.csv.gz')
 if not p.exists():real(name,cache,end)[['date','known','ticker','family','cluster']].to_csv(p,index=False)
 t=read(p,parse_dates=['date','known'])
 assert (t.known<t.date).all()
 return t
s.frame=u.frame=po.frame=regen
def rd(f,*a,**kw):
 fn=Path(str(f)).name
 if fn=='ORDINI_'+m+'.csv.gz':f=B/(m+'_MOMENTUM_2020.csv')
 if fn.startswith('NASTRO_'):f=B/(m+'_marks.csv.gz')
 return read(f,*a,**kw)
tag='INTRAMESE' if m=='TR' else 'SOSTITUTO'
for end in [u.market.LAST,u.CUT]:
 with patch.object(pd,'read_csv',rd):
    plans,audit,tr=u.build(m,F/'corrette',Path('archive').resolve(),end)
 p=plans[tag][['known','a','b']].dropna()
 p=p[p.index<'2026-11-02']
 assert (p.known<p.index).all()
 if end==u.CUT:
    pd.testing.assert_frame_equal(p,full.loc[:end],check_dtype=False)
    print(m,end,len(p),'prefix OK',flush=True);continue
 full=p
 ref=read('tmp12/'+m+'_109.csv',parse_dates=['date','known']).set_index('date')
 ref=ref[ref.index<'2026-11-02']
 z=ref.join(p,how='outer',rsuffix='_nuovo')
 z['ordine']=(z.a==z.a_nuovo)&(z.b==z.b_nuovo);z['coppia']=z.ordine|((z.a==z.b_nuovo)&(z.b==z.a_nuovo))
 z['data_ok']=z.known==z.known_nuovo
 assert z.data_ok.all()
 z.to_csv(B/(m+'_piani.csv'))
 print(m,len(p),z.ordine.sum(),z.coppia.sum(),z[~z.ordine].index,flush=True)
