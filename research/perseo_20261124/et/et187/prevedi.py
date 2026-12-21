"""Stime espansive, tutte precedenti alla prima apertura del mese. Nessun uso delle repliche di verifica nel fit."""
from isolati import *
def predict7(x,y,ks,take,test,persist=False):
 lab=np.broadcast_to(ks.reshape(1,-1,*([1]*(x.ndim-3))),y.shape)
 train=np.isfinite(y)&np.isfinite(x).all(-1)&np.broadcast_to(take.reshape(1,-1,*([1]*(x.ndim-3))),y.shape)
 mask=np.zeros(x.shape[0],bool);mask[TRN]=True;train[~mask]=False
 a=x[train];b=y[train];days,idx,n=np.unique(lab[train],return_inverse=True,return_counts=True)
 wt=1/n[idx]/len(n);mu=wt@a;std=np.sqrt(wt@((a-mu)**2));std[std<1.e-10]=1.
 a=np.clip((a-mu)/std,-3,3);v=wt@a;q=wt@b
 beta=np.linalg.solve(((a-v).T*wt)@(a-v)+np.eye(a.shape[1]),((a-v).T*wt)@(b-q))
 yhat=(np.clip((x[:,test]-mu)/std,-3,3)-v)@beta+q
 if persist:yhat=yhat.clip(0,1)
 return yhat,q,len(b),len(days),train, np.r_[mu,std,v,beta,q]
def decide(risk,side,persist,ref,value):
 # 0 invariato, -1 difesa, 1 o 2 lato da sovrappesare.
 pa=risk&(persist>ref);na=risk&(value[:,:,0]>0);rp=pa&na
 prefer=np.where(side==1,value[:,:,1],value[:,:,2])
 op=np.where(prefer>0,side,0)
 zero=np.zeros_like(side)
 def flag(r,o=zero):return np.where(r,-1,o)
 return np.stack([zero,flag(risk),side,flag(risk,side),flag(pa),flag(na),flag(rp),op,flag(rp,side),flag(rp,op)],1).astype(np.int8)
def estimate(m):
 dates=pd.DatetimeIndex(np.load(W/f'prices_{m}.npz')['dates'])
 a=np.load(WORK/f'iso_{m}.npz');ks=a['k'];ix=a['ix'];h=a['h']
 raw=np.load(T/f'input_{m}.npz');old=np.load(T/f'pred_{m}.npz')
 x=raw['X'][:,ix];u=raw['U'][:,ix,:2];v=a['vals'][:,:,:,0];ret=a['ret']
 p=np.where(ret[:,:,0]<=-.03,(ret[:,:,1]<=-.03).astype(float),np.nan)
 clock=dates[ks].to_period('M').asi8;mo=dates.to_period('M').asi8
 pred=np.full((301,len(ks),4),np.nan);rate=np.full((len(ks),4),np.nan)
 logs=[];coeff=[]
 for t0 in range(START,START+34):
  test=clock==t0;first=np.where(mo==t0)[0][0]
  assert test.any() and first<=ks[test].min()
  for k,(features,y,end,col) in enumerate([(x,p,ks+5,0),(x,v[:,:,0],h+1,1),(u,v[:,:,1:],h+1,slice(2,4))]):
   take=end<first
   ans,q,n,l,fit,beta=predict7(features,y,ks,take,test,k==0)
   sel=np.any(fit,axis=(0,2) if k==2 else 0)
   assert not fit[IR].any() and end[sel].max()<first
   pred[:,test,col]=ans;rate[test,col]=q;coeff.append(beta)
   logs.append([m,str(pd.Period(ordinal=t0,freq='M')),['persistenza','difesa','peso'][k],dates[first].date(),dates[ks[sel].max()].date(),dates[end[sel].max()].date(),n,l,q])
 risk=old['hits'][:,ix,0];side=old['sides'][:,ix]
 flag=decide(risk,side,pred[:,:,0],rate[:,0],pred[:,:,1:])
 flag[:,:,clock<START]=0
 assert not flag[:,0].any()
 for i,j in [(4,1),(5,1),(6,4),(6,5),(7,2)]:assert ((flag[:,i]==0)|(flag[:,i]==flag[:,j])).all()
 np.savez_compressed(WORK/f'pred_{m}.npz',pred=pred,rate=rate,flag=flag,coeff=coeff,pr=old['pred'][:,ix,0],side=side,risk=risk)
 print(m,'stime complete',flush=True)
 return logs
if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as ex:logs=ex.map(estimate,M)
 save7(pd.DataFrame(sum(logs,[]),columns='area mese oggetto inizio ultimaOrigine ultimoEsito righe date media'.split()),'stime.csv')
