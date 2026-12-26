from pathlib import Path
import numpy as np,pandas as pd,sys,warnings,functools
from unittest.mock import patch
B=Path('W07');F=Path('orig/Perseo_F29/frozen');P=F/'project'
sys.path.insert(0,str(P/'u109'))
import prova as u, posizioni as po,selezione as s
warnings.filterwarnings('ignore',category=RuntimeWarning)
def cache(name,cache,end):
 p=B/(name+str(end.date())+'_gruppi.csv.gz')
 if not p.exists():real(name,cache,end)[['date','known','ticker','family','cluster']].to_csv(p,index=False)
 return pd.read_csv(p,parse_dates=['date','known'])
real=u.frame
s.frame=u.frame=po.frame=cache
read=pd.read_csv
rows=[]
for m in sys.argv[1:]:
 tag='INTRAMESE' if m=='TR' else 'SOSTITUTO'
 ref=read('tmp12/'+m+'_109.csv',parse_dates=['date','known']).set_index('date')
 ref=ref[ref.index<'2026-11-02']
 for case in ['csv','stabile','piena','archivio']:
  def rd(f,*a,**kw):
   if Path(str(f)).name=='ORDINI_'+m+'.csv.gz' and case!='archivio':
    if case!='csv':kw['float_precision']='round_trip'
    f=B/(m+('_csv.csv' if case=='csv' else '_ordini.csv'))
   if 'NASTRO_' in str(f) and case in ['stabile','piena']:kw['float_precision']='round_trip'
   return read(f,*a,**kw)
  src=(P/'u108/posizioni.py').read_text()
  src=src[src.index('def book_at_close'):src.index('def selection(')]
  if case=='stabile':
   src=src.replace('result[day]=value.',"result[day]=(value.sort_index()/value.sum()).round(12).")
  env=dict(po.__dict__);exec(src,env);po.book_at_close=u.book_at_close=env['book_at_close']
  for end in [u.market.LAST,u.CUT] if case in ('stabile','csv') else [u.market.LAST]:
   with patch.object(pd,'read_csv',rd):
    plans,audit,tr=u.build(m,F/'corrette',Path('archive').resolve(),end)
   p=plans[tag][['known','a','b']].dropna()
   p=p[p.index<'2026-11-02']
   assert (p.known<p.index).all()
   if end==u.CUT:
    pd.testing.assert_frame_equal(p,full.loc[:end],check_dtype=False)
    print(m,case,end,len(p),'prefix OK',flush=True);continue
   full=p;z=ref.join(p,how='outer',rsuffix='_nuovo')
   z['ordine']=(z.a==z.a_nuovo)&(z.b==z.b_nuovo);z['coppia']=z.ordine|((z.a==z.b_nuovo)&(z.b==z.a_nuovo))
   z['data_ok']=z.known==z.known_nuovo
   assert z.data_ok.all(),z[~z.data_ok]
   z.to_csv(B/(m+'_'+case+'_piani.csv'))
   rows.append([m,case,len(p),z.ordine.sum(),z.coppia.sum(),len(p.loc[:u.CUT]) if case in ['stabile','csv'] else 0])
   print(rows[-1],z[~z.coppia].index,flush=True)
   if case=='archivio':assert z.ordine.all()
 pd.DataFrame(rows,columns='area versione piani ordine coppie prefisso'.split()).to_csv(B/(m+'_parita.csv'),index=False)
