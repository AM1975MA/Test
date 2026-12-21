"""Calcola tutte le regole, con lettura separata delle repliche di controllo."""
from model import *
import json,hashlib
TRAIN=[r for r in range(1,301) if (r-1)%100<70]; VALID=[r for r in range(1,301) if r not in TRAIN]
SEAL=OUT/'scelta.json'
def statsgrid(Y,rules):
 # y= (n,features); asse finale [cagr,dd]
 a=Y[:,:,0];d=Y[:,:,1]
 med,p10=np.percentile(a,[50,10],axis=0)
 return pd.DataFrame(dict(rule=rules,med=med,p10=p10,mean=a.mean(0),dd90=np.percentile(d,90,axis=0))).sort_values(['med','p10','rule'],ascending=[False,False,True])
def compute(r):
 pred=train(('D',r))
 mats=[]
 for m in M:
  t=path(m,r);z=t.z;ff=signal(t,pred,'C');both=[]
  cuts=z.months[[0,22,34,46,24,36,48,58]]
  for num,rule in enumerate(GRID):
   if num>=625 and not ff.any():
    both.extend(both[:625]);break
   x=run(t,rule,flip=ff if num>=625 else None)['nav']
   v=x[z.start:];cagr=(v[-1]/v[0])**(1/z.y)-1;dd=1.-np.min(v/np.maximum.accumulate(v))
   both.append([cagr,dd,*np.log(x[cuts]/v[0])[1:]])
  mats.append(both)
 return np.array(mats),pred
def step(stage):
 assert stage in ['train','valid']
 if stage=='valid':assert SEAL.exists()
 setup()
 R=TRAIN if stage=='train' else VALID
 L=[];B=[];now=time.time()
 with mp.get_context('fork').Pool(8) as ex:
  for i,(g,y) in enumerate(ex.imap(compute,R,1)):
   L.append(g);B.append(y)
   if (i+1)%10==0:print(stage,i+1,'/',len(R),time.time()-now,flush=True)
 a=np.stack(L);p=np.stack(B)
 assert a.shape==(len(R),3,1250,9) and np.isfinite(a).all()
 np.savez(W/f'grid_{stage}.npz',R=R,X=a,P=p)
 df=statsgrid(a.reshape(-1,len(GRID),a.shape[-1]),GRID)
 write(df,f'griglia_{stage}.csv')
 print(df.head(5).to_string(index=False),flush=True)
if __name__=='__main__':step(sys.argv[1])
