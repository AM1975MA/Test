"""Materializza i sorgenti della selezione ET200 a partire dalla versione bloccata ET198."""
from pathlib import Path
src=Path('et198');dst=Path('et200')
def generate(old,new,repl,main):
 s=(src/old).read_text().split("if __name__")[0].replace('tmp198','tmp200').replace('et198/out','et200/out')
 for a,b in repl:
  assert a in s,a
  s=s.replace(a,b)
 (dst/new).write_text(s+main)
generate('coppie.py','coppie.py',[
 ('masks=dynamic[:,0];allowed=masks[-1]',"""base=np.vstack((np.ones(n,bool),np.load(W/f'mask_{m}.npy')))[valid_idx]
 masks=np.tile(base,(3,1));allowed=masks[90]
 zz=np.load(T/f'ordine_{m}.npz');ro=zz['order'];mo=pd.DatetimeIndex(zz['dates']).searchsorted(days[ix],side='right')-1
 assert np.array_equal(names,pd.read_csv(W/f'families_{m}.csv').ticker)"""),
 ('swap=np.load(T/"scambi.npy")',"""swap=np.tile(np.load(R/f'tmp195/scambi_{m}.npy')[0],(3,1,1))"""),
 ('masks=dynamic[:,e];',''),
 ('  for i,mask in enumerate(masks):',"""  ranks3=[ra];opts3=[order]
  for variant in (1,2):
   if mo[e]<0:
    ranks3.append(ra);opts3.append(order);continue
   new=ro[variant,mo[e]]
   assert (new[ra]>=0).all()
   ranked_new=ra[np.argsort(new[ra],kind='stable')]
   ranks3.append(ranked_new)
   opts3.append(np.r_[ranked_new[avail[ranked_new]],order[~np.isfinite(rr[order])]])
  for i,mask in enumerate(masks):
   neworder=opts3[i//91];newra=ranks3[i//91]"""),
 ('orank=order[mask[order]]','orank=neworder[mask[neworder]]'),
 ('ranked=ra[mask[ra]]','ranked=newra[mask[newra]]'),
 ('pack[typ][-1],arch["plan"][0]','pack[typ][:91],arch["plan"][valid_idx]'),
 ('modes[typ][-1],arch["mode"][0]','modes[typ][:91],arch["mode"][valid_idx]'),
 ('assert np.take_along_axis(np.concatenate((dynamic,np.ones((*dynamic.shape[:2],1),bool)),2),ii,2).all()','assert np.column_stack((masks,np.ones(nd,bool)))[np.arange(nd)[:,None,None],ii].all()')],
"""if __name__=='__main__':
 import multiprocessing as mp
 with mp.get_context('fork').Pool(3) as pool:pool.map(dense,[(m,0) for m in ['TR','EU','USA']])
""")
generate('pesi199.py','pesi200.py',[
 ('range(182)','range(273)'),('a[-1],old["id"][0,:,:2]','a[:91],old["id"][idx,:,:2]'),('U[-1],xu[0]','U[:91],xu[idx]'),
 ('out[-1],np.load','out[:91],np.load'),("['alert'][-1]","['alert']"),('[(2,"TR")]','enumerate(areas)'),('feat[-1],orig[-1,:,:6]','feat[:91],orig[:,:,:6]'),('ww[-1],ref[-1]','ww[:91],ref')],
"""if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as pool:
  pool.map(make,areas)
  pool.map(weekly,areas)
 din()
""")
