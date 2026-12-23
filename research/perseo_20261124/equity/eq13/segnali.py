"""Rigenera le traiettorie per le scelte congelate. Eseguire dalla radice di EQ12."""
import sys
sys.path.insert(0,'eq12')
from stime import *
import etichette as et
import warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)
collega()
D=Path('esecuzione')
R=Path('eq13')
a=arrays('TR')
lr=np.diff(np.log(a['close']),axis=0,prepend=np.nan)
common=np.load(D/'C/segnali.npz')['plans']
audit=[]
def rm(k,end,x,y):
 r=lr[offset+k-63:offset+end-1,[x,y]]
 ok=np.isfinite(r).all(1);x,y=np.where(ok[:,None],r,0.).T
 def mov(t):
  s=np.r_[0.,np.cumsum(t)];return s[63:]-s[:-63]
 d=mov(ok);u=mov(x);v=mov(y)
 rho=(d*mov(x*y)-u*v)/np.sqrt((d*mov(x*x)-u*u)*(d*mov(y*y)-v*v))
 return (d>=45)&(rho<.7)
# La base di sviluppo resta ferma. Cambiano solo gli ETF e le date ammesse in verifica.
code=src('eq12/stime.py','def weekly(z','def piani')
code=code.replace(' mo=days[ks]',""" ii=new.searchsorted(ks,side='right')-1
 a[210:]=aa[:,ii];b[210:]=bb[:,ii]
 mo=days[ks]""").replace('days[ix[pi]]','days[new[ii]]').replace('ks!=ix[pi]','ks!=new[ii]').replace(' f=z.f',' grant &= (ii>=0)\n f=z.f')
exec(code)
for tag in 'AC':
 B=D/tag
 (T/tag/'date_TR.csv').write_bytes((B/'date_TR.csv').read_bytes())
 z=ambiente('TR',T/tag)
 offset=pd.DatetimeIndex(a['dates']).get_loc(z.days[0])
 z0=copy.copy(z);orig=z.ix[z.test];ref=dict(np.load(B/'piani.npz'))
 assert np.array_equal(ref['r'],TEST)
 main=orig.searchsorted(common)
 if tag=='A': main=np.arange(82)
 else:assert np.array_equal(orig[main],common)
 extra=np.setdiff1d(np.arange(len(orig)),main)
 assert (orig[main]<=common).all() and len(extra)==(23 if tag=='C' else 0)
 old=np.load(B/'o7_input.npz');oa,ob=old['a'],old['b']
 paths=[[path('TR',j,k) for j in TEST] for k in ['D','NO_CLUSTER']]
 dinw=np.load(B/'din.npy')[210:]
 for j,t in enumerate(paths[1]):t.info[z.test,1]=dinw[j]
 configs=[(tag,np.arange(len(orig)),orig),(tag+'M',main,common)]
 for e in extra:
  sel=np.delete(np.arange(len(orig)),e);configs.append(('O'+str(e),sel,orig[sel]))
 for label,sel,new in configs:
  assert (new>=orig[sel]).all() and (np.diff(new)>0).all()
  zz=copy.copy(z);zz.ix=np.ascontiguousarray(new);zz.first=new[0];zz.empty=np.zeros(len(sel),'u1');zz.unit=np.ones(len(sel))
  aa,bb=oa[210:,sel],ob[210:,sel]
  al,log=weekly(z,oa,ob)
  count=91 if not label.startswith('O') else 1
  ids=np.full((count,2,z.n,2),1848,'i8');w=np.zeros_like(ids,float);mode=np.zeros(ids.shape[:-1],'u1')
  for l,group in enumerate(paths):
   if count==1 and l==0:continue
   for j in range(91-count,91):
    jj=j-(91-count);t=copy.copy(group[j]);t.z=zz
    t.ids=np.ascontiguousarray(t.ids[z.test][sel]);t.info=np.ascontiguousarray(t.info[z.test][sel])
    assert np.array_equal(t.ids,(aa if l else bb)[j])
    ids[jj,l],w[jj,l]=run(t,'E0000' if l else 'U0000',output=True)
    for k,end,(x,y) in zip(new,np.r_[new[1:],z.n],t.ids):
     mode[jj,l,k:end]=rm(k,end,x,y)
    if label==tag:
     for field,v in [('ids',ids),('w',w),('mode',mode)]:
      np.testing.assert_array_equal(v[j,l,:-1],ref[field][j,l*4,:-1])
  if label==tag:np.testing.assert_array_equal(al,ref['alert'])
  audit.append([tag,label,len(new),count,int(np.count_nonzero(al[-count:])),str(z.days[orig[int(label[1:])]].date()) if count==1 else ''])
  np.savez_compressed(T/(label+'.npz'),ix=new,ids=ids,w=w,mode=mode,alert=al[-count:])
  print(audit[-1],flush=True)
pd.DataFrame(audit,columns='origine variante piani panieri avvisi omessa'.split()).to_csv(R/'calendario.csv',index=False)
