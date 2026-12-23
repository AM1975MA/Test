"""EQ13T. Ripristino dei segnali a partire da EQ12 con le regole di EQ13."""
import sys
sys.path.insert(0,'eq12')
from stime import *
import etichette as et
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
collega()
D=Path('esecuzione')
R=Path('eq13t')
# Mantiene gli stessi regressori e gli stessi 210 panieri di stima per area.
exec(src('eq13/segnali.py','def rm(','for tag in '))
code=src('eq12/stime.py','def din(','def weekly(z').replace('==2]', '==area]').replace('def din(', 'def pesi_m(')
exec(code)
cal=[]
for area,m in enumerate(M):
 a=arrays(m)
 lr=np.diff(np.log(a['close']),axis=0,prepend=np.nan)
 dates=pd.DatetimeIndex(np.load(T/f'prices_{m}.npz')['dates'])
 freq=dates.to_period('M')
 firsts=[]
 for tag in 'AC':
  v=np.load(D/tag/f'plans_{m}_D.npz')
  ix=v['ix'][v['plan'][0,:,0]!=len(a['names'])]
  firsts.append(ix[~freq[ix].duplicated()])
  assert len(firsts[-1])==82
 common=np.maximum(*firsts)
 if m=='TR':np.testing.assert_array_equal(common,np.load(D/'C/segnali.npz')['plans'])
 for tag in 'AC':
  B=D/tag
  z=ambiente(m,T/tag)
  offset=pd.DatetimeIndex(a['dates']).get_loc(z.days[0])
  orig=z.ix[z.test]
  main=np.flatnonzero(~freq[orig].duplicated())
  assert len(main)==82 and np.array_equal(freq[orig[main]],freq[common]) and (orig[main]<=common).all()
  group=TRAIN+TEST
  assert group[-1]==0
  paths=[[path(m,j,k) for j in group] for k in ['D','NO_CLUSTER']]
  ob,oa=[np.array([t.ids[z.test] for t in g]) for g in paths]
  assert oa.shape==ob.shape and (oa<z.cash).all() and (ob<z.cash).all()
  for mm in M:
   ln=T/tag/f'etichette{mm}.npy'
   if not ln.exists():ln.symlink_to((B/ln.name).resolve())
  pesi_m(T/tag,T/tag)
  dw=np.load(T/tag/'din.npy')
  if m=='TR':
   ref=dict(np.load(B/'piani.npz'))
   np.testing.assert_array_equal(dw,np.load(B/'din.npy'))
   for y,key in [(oa,'a'),(ob,'b')]:np.testing.assert_array_equal(y,np.load(B/'o7_input.npz')[key])
  paths[1][-1].info[z.test,1]=dw[-1]
  for label,sel,new in [(tag,np.arange(len(orig)),orig),(tag+'M',main,common)]:
   assert (new>=orig[sel]).all() and (np.diff(new)>0).all()
   zz=copy.copy(z);zz.ix=np.ascontiguousarray(new);zz.first=new[0];zz.empty=np.zeros(len(sel),'u1');zz.unit=np.ones(len(sel))
   aa,bb=oa[210:,sel],ob[210:,sel]
   al,log=weekly(z,oa,ob)
   assert (log.ultimo_esito<log.mese).all()
   log.to_csv(T/f'weekly_{m}_{label}.csv',index=False)
   ids=np.full((2,z.n,2),z.cash,'i8');w=np.zeros_like(ids,float);mode=np.zeros(ids.shape[:-1],'u1')
   for l,g in enumerate(paths):
    t=copy.copy(g[-1]);t.z=zz
    t.ids=np.ascontiguousarray(t.ids[z.test][sel]);t.info=np.ascontiguousarray(t.info[z.test][sel])
    assert np.array_equal(t.ids,(aa if l else bb)[-1])
    ids[l],w[l]=run(t,'E0000' if l else 'U0000',output=True)
    for k,end,(x,y) in zip(new,np.r_[new[1:],z.n],t.ids):
     mode[l,k:end]=rm(k,end,x,y)
    if label==tag:
     np.testing.assert_array_equal(mode[l,orig[0]:-1],t.mode[orig[0]:-1])
     if m=='TR':
      for field,v in [('ids',ids),('w',w),('mode',mode)]:
       np.testing.assert_array_equal(v[l,:-1],ref[field][-1,l*4,:-1])
   if m=='TR' and label==tag:np.testing.assert_array_equal(al,ref['alert'])
   cal.append([m,label,z.cash,len(new),int(sum(new!=orig[sel])),np.count_nonzero(al[-1]),str(dates[new[0]].date()),str(dates[new[-1]].date())])
   np.savez_compressed(T/f'{m}_{label}.npz',ix=new,ids=ids,w=w,mode=mode,alert=al[-1],pairs=aa[-1],classic=bb[-1])
   print(cal[-1],flush=True)
  del paths,z,zz,t,g
pd.DataFrame(cal,columns='area ramo catalogo piani rinvii avvisi primo ultimo'.split()).to_csv(R/'calendario.csv',index=False)
