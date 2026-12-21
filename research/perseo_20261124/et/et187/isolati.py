"""ET187. Una modifica alla volta sullo stesso conto D2. Eseguire dalla radice estratta."""
import sys,os
from pathlib import Path
for key0 in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key0]='1'
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'et186'))
import esegui as sim
from esegui import *
from campioni import calend,MESI
OUT=root/'et187/out';WORK=root/'tmp187'
for dest in (OUT,WORK):dest.mkdir(parents=True,exist_ok=True)
PR=['DIN','R','O','X','P','N','RP','ON','C','CN']
ID=PR.index;IR=np.r_[VAL,0]
def save7(x,name):
 x.to_csv(OUT/name,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(name).endswith('.gz') else None)
def dates7(m):
 return pd.read_csv(O/f'calendario_{m}.csv').query('extra').copy()
def work7(job):
 m,rs=job;z=market(m);n=z.n
 al=np.zeros(n,np.int32);g=prep[m];p=g.plan
 ks,reset=g.ks,g.reset
 vals=np.full((len(rs),len(ks),3,13),np.nan)
 ret=np.full((len(rs),len(ks),2),np.nan)
 for j,r in enumerate(rs):
  t=path(m,r,'NO_CLUSTER');ids,w=targets(t,g.w[r,0])
  base,_,_,_=launch(z,t,ids,w,'DIN',0,al,p,r,'DIN',False)
  ref=base['nav']
  np.testing.assert_array_equal(ref[z.months[24]:],g.nav[r])
  assert np.array_equal(ids[ks],g.etfs[r])
  for i,(k,h) in enumerate(zip(ks,reset)):
   if k+5<n:
    curve=ref[k+1:k+6]/ref[k]-1
    ret[j,i]=[curve.min(),curve[-1]]
   if h+1>=n:continue
   for a,s in enumerate((-1,ids[k,0]+1,ids[k,1]+1)):
    al[k]=s
    x,ac,_,_=launch(z,t,ids,w,'DIN',0,al,p,r,'W',False)
    al[k]=0
    if ac[k]==0:continue
    assert ac[k]==s and x['nav'][k]==ref[k]
    nav=x['nav'];b=ref[k]
    v=vals[j,i,a]
    v[0]=np.log(nav[h+1]/ref[h+1])
    v[1]=np.log(nav[h]/ref[h])
    v[2]=(x['fees'][k:h+1].sum()-base['fees'][k:h+1].sum())/b
    v[3]=(x['fees'][h]-base['fees'][h])/b
    v[4]=x['fees'][h]/b
    v[5]=x['orders'][k]
    v[6]=x['orders'][h]
    v[7]=x['orders'][k:h+1].sum()-base['orders'][k:h+1].sum()
    v[8]=base['orders'][h]
    v[9]=x['stops'][h];v[10]=base['stops'][h]
    v[11]=np.log1p(-x['fees'][h]/nav[h])-np.log1p(-base['fees'][h]/ref[h])
    v[12]=(x['fees'][k]-base['fees'][k])/b
 return rs,ret,vals
def go():
 global prep
 setup();load6();prep={}
 for m in M:
  z=market(m);ev=dates7(m);ks=ev.k.to_numpy();ix=ev.index.to_numpy()
  inp=np.load(T/f'input_{m}.npz');w=inp['w'];names=inp['id'][:,ix,:2]
  p=np.isin(np.arange(z.n),z.ix).astype(np.uint8)
  reset=np.minimum(ks+5,ev.prossimo.to_numpy())
  assert not p[ks].any() and np.all(reset>ks)
  prep[m]=NS(ks=ks,reset=reset,w=w,etfs=names,plan=p,nav=np.load(T/f'percorsi_{m}.npz')['nav'][:,0])
  ret=np.full((301,len(ks),2),np.nan);vals=np.full((301,len(ks),3,13),np.nan)
  jobs=[(m,list(range(j,min(j+6,301)))) for j in range(0,301,6)]
  with mp.get_context('fork').Pool(7) as ex:
   for rs,y,a in ex.imap(work7,jobs):ret[rs]=y;vals[rs]=a
  t=inp['Y'][:,ix,0];assert np.array_equal((ret[:,:,0]<=-.03),t==1)
  assert np.array_equal(np.isfinite(ret[:,:,0]),np.isfinite(t))
  np.savez_compressed(WORK/f'iso_{m}.npz',k=ks,h=reset,ret=ret,vals=vals,ix=ix)
  print(m,len(ks),'modifiche isolate',np.isfinite(vals[:,:,:,0]).sum((0,1)),flush=True)
if __name__=='__main__':go()
