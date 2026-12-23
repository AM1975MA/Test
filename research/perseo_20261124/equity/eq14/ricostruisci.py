from pathlib import Path
import numpy as np,pandas as pd,sys,warnings,hashlib
F=Path('orig/Perseo_F29/frozen');P=F/'project'
sys.path.insert(0,str(P/'u109'))
import prova as u
warnings.filterwarnings('ignore',category=RuntimeWarning)
def run(m):
 tag='INTRAMESE' if m=='TR' else 'SOSTITUTO'
 if m!='TR':
  for k in ['base','tail']:
   nm,h=u.INPUT[k];f=next(Path('archive').resolve().rglob(nm))
   with open(f,'rb') as z:assert hashlib.file_digest(z,'sha256').hexdigest()==h
 for end in [u.market.LAST,u.CUT]:
  plans,audit,tr=u.build(m,F/'corrette',Path('archive').resolve(),end)
  p=plans[tag][['known','a','b']].dropna()
  if end==u.CUT:
   pd.testing.assert_frame_equal(p,full.loc[:end],check_dtype=False)
   print(m,'prefisso ok',len(p),flush=True);continue
  full=p
  ref=pd.read_csv(F/'m5'/f'plan_{m}.csv',parse_dates=['date','known']).set_index('date')[['known','a','b']].dropna().loc[:end]
  print(m,len(p),len(ref),p.compare(ref) if p.index.equals(ref.index) else p.index.symmetric_difference(ref.index),flush=True)
  p.to_csv(f'tmp12/{m}_109.csv')
  plans['U108'][['known','a','b']].dropna().to_csv(f'tmp12/{m}_108.csv')
  tr.to_csv(f'tmp12/{m}_tr.csv',index=False)
  audit.to_csv(f'tmp12/{m}_audit.csv',index=False)
  assert (p.known<p.index).all()
for m in sys.argv[1:]:run(m)
