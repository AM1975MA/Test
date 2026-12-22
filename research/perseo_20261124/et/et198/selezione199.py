"""Genera le stesse scelte ET197 sulla maschera adattiva e sui controlli appaiati."""
from pathlib import Path
import numpy as np,pandas as pd,sys,subprocess
R=Path.cwd();T=R/'tmp198'
sys.path[:0]=['et197','et195','et182']
import filtro_f7 as f
plans=pd.read_csv(R/'et12/dati/piani.csv',parse_dates=['date','known'])
fore=f.syn.source();qs=[]
z=np.load(T/'adattivo_TR.npz');masks=z['mask'];dates=pd.DatetimeIndex(z['dates'])
ix=np.r_[0,np.load('tmp192/piani_TR.npz')['r'],np.zeros(91,int)]
assert len(ix)==183
for m in ['USA','EU','TR']:
 s=f.inputs(m,plans)
 assert np.array_equal(s.names,pd.read_csv('tmp/families_'+m+'.csv').ticker)
 dyn=np.repeat(s.mask[ix,None,:],len(s.p),axis=1)
 if m=='TR':
  mo=dates.searchsorted(s.p.date,side='right')-1
  assert (mo>=0).sum()==43
  dyn[1:92,mo>=0]&=masks[1,mo[mo>=0]][None]
  dyn[92:182,mo>=0]&=masks[2:,mo[mo>=0]]
  np.save(T/'eventi.npy',dyn[1:])
 s.mask=dyn;s.available=(np.take_along_axis(dyn,s.origin.clip(min=0)[None],2)&(s.origin>=0)).all(2)
 s.status=np.full(s.available.shape,'NO_M6',object)
 s.swaps=np.full((*s.available.shape,2),-1,dtype=np.int64)
 qs.append(f.proposals(s,fore))
p=f.calibrate(pd.concat(qs,ignore_index=True))
f.guard(s,p[(p.market=='TR')&(p.date>=dates[0])&(p.replica>0)])
arch=np.load(R/'tmp/swap_TR.npy')
s.swaps[:,mo<0]=arch[ix][:,mo<0]
np.testing.assert_array_equal(s.swaps[-1],arch[0])
np.save(T/'scambi.npy',s.swaps[1:]);p.to_csv(T/'proposte.csv.gz',index=False)
def patch(old,new,repl):
 t=Path('et197/'+old).read_text().replace('tmp197','tmp198').replace('et197/out','et198/out')
 for a,b in repl:
  assert a in t,a
  t=t.replace(a,b)
 dst=Path('et198/'+new);dst.write_text(t)
 subprocess.run([sys.executable,str(dst)],check=True)
patch('selezione.py','coppie.py',[('allowed=masks[0]','allowed=masks[-1]'),('[typ][0],arch','[typ][-1],arch')])
patch('pesi197.py','pesi199.py',[('range(94)','range(182)'),('a[0],old','a[-1],old'),('U[0],xu','U[-1],xu'),('out[0],np','out[-1],np'),('feat[0],orig','feat[-1],orig'),('ww[0],ref','ww[-1],ref')])
patch('piani.py','piani199.py',[('from pesi197','from pesi199'),('(94,5','(182,5'),('x[0,[','x[-1,['),('r=np.arange(94)',"r=np.r_[ref['r'],np.zeros(91,int)]")])
