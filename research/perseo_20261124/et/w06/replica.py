from pathlib import Path
import sys,os
P=Path(__file__).resolve().parent
os.chdir(P.parent/'D2')
sys.path.insert(0,str(Path('et188').resolve()))
from conti import *
from broker import _Fill
results=[]
for m in ['TR','USA','EU']:
 z=market(m);n=z.n
 ref=np.load(TEMP/f'conti_{m}.npz');ks=ref['k'];A=ref['avvisi'][-1]
 old=np.load('../tmp190/conti_'+m+'.npz');navs=old['nav'][-1];size=old['sizes'];orders=old['fills'];pos=size[:-32].sum()
 assert old['r'][-1]==ref['r'][-1]==0
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 goal={k:(t,ids,w) for k,t,ids,w in goals(m,0)}
 sav={}
 for b,label in enumerate(old['labels']):
  key=label.split('+')[0];t,ids,w=goal[key]
  al=np.zeros(n,np.int32);al[ks]=A[names.index(key),modes.index('O_7') if b==5 else 0]
  for sc in range(4):
   y,nav,ac,f=compute(z,t,key,0,ids,w,sc,al,plan,buf,arr)
   chk=check(z,key,0,sc,f,nav,None)
   assert np.array_equal(nav,navs[b,sc]) and np.array_equal(f,orders[pos:pos+len(f)])
   pos+=len(f)
   for j,k in [(0,0),(24,9)]:
    v=nav[z.months[j]:];years=(z.days[-1]-z.days[z.months[j]]).days/365.2425
    results.append([m,label,SC[sc],58-j,100*y[k],100*y[k+1],len(f),chk[1],100*((v[-1]/v[0])**(1/years)-1),100*(1-v/np.maximum.accumulate(v)).max()])
  if label in ['UNICA','E0013','E0414']:
   sav[label+'_w']=w;sav[label+'_ids']=ids;sav[label+'_nav']=navs[b,0]
   sav['mode']=t.mode;sav['info']=t.info;sav['ix']=z.ix;sav['pair']=t.ids;sav['plan']=t.raw
 assert pos==len(orders)
 np.savez_compressed(P/(m+'_origine.npz'),**sav)
 print(m,'ok',flush=True)
pd.DataFrame(results,columns='area modello scenario mesi CAGR DD ordini_interi errNAV ricalcoloCAGR ricalcoloDD'.split()).to_csv(P/'replica.csv',index=False)
