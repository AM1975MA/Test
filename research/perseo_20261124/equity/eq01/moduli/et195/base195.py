from pathlib import Path
import numpy as np,pandas as pd,os,sys
D=Path(__file__).resolve().parent
R=D.parent;T=R/'tmp195';O=D/'out'
O.mkdir(exist_ok=True);T.mkdir(exist_ok=True)
areas=['USA','EU','TR']
sectors='integro oro_argento materiali tecnologia finanziari energia industria salute comunicazioni discrezionali essenziali utilities immobiliare semiconduttori banche'.split()
sub={'materiali':'oro_argento','tecnologia':'semiconduttori','finanziari':'banche'}
names=['UNICA','UO','X','E0013','F7','C']
scs=['base','cost','lag','joint']
idx=np.r_[71:101,171:201,271:301,0];eps=1e-12
gr={'catalogo':slice(90,91),'panieri':slice(90)}
def map195(m):
 a=pd.read_csv(T/f'mappa_{m}.csv')
 assert a.ticker.is_unique and a.ticker.tolist()==pd.read_csv(R/f'tmp/families_{m}.csv').ticker.tolist()
 return a
def drop(m,s):
 return map195(m).settore.isin({s,sub.get(s,s)}).to_numpy()
def masks(m):
 a=np.load(R/f'tmp/mask_{m}.npy')
 base=np.vstack((np.ones(a.shape[1],bool),a))[idx]
 return np.stack([base&~drop(m,s) for s in sectors])
def save(n,cols,rows,folder=O):
 a=pd.DataFrame(rows,columns=cols.split())
 a.to_csv(folder/(n+'.csv'),index=False,float_format='%.12g')
if __name__=='__main__':
 save('copertura','area esclusione universo rimossi residui panieriToccati',[[m,s,len(y),int(y.sum()),int((~y).sum()),int((v[:90]!=b[:90]).any(-1).sum())] for m in areas for b in [masks(m)[0]] for s,v in zip(sectors,masks(m)) for y in [drop(m,s)]])
