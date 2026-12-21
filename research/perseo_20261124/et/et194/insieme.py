"""Solo diagnosi TR ex post. Il gruppo deriva dai tre contributi principali nel catalogo."""
from base import *
z,v,ix,d=load('TR');start=ix[24];nav=v[:,:,0,start:]
p=pd.read_csv(T/'sensibilita.csv');ids=p.query("area=='TR' and j==90 and ref=='UNICA'").etf.unique()
assert len(ids)==3
ind=np.flatnonzero(np.isin(z['tickers'],ids));assert len(ind)==3
keep=z['used'][ind];price=z['op'][:,ind]
adj=np.zeros_like(nav[:,:,:-1]);on=np.zeros((91,4),int)
for b,f in enumerate(np.split(z['fills'],np.cumsum(z['sizes'])[:-1])):
 j,i=divmod(b,4)
 for c,k in enumerate(keep):
  u=f[f['id']==k];q=np.bincount(u['day'],u['qty'],minlength=len(d)).cumsum()
  paid=np.bincount(u['day'],u['qty']*u['price']+u['fee'],minlength=len(d))
  pnl=np.diff(np.r_[0,q[:-1]*price[1:,c]])-paid[:-1]
  adj[j,i]+=pnl[start:]/nav[j,i,:-1]
  on[j,i]+=int(abs(pnl[start:]).max()>1e-8)
x=np.diff(nav,axis=-1)/nav[:,:,:-1]
assert (x-adj>-1).all()
net=np.log1p(x-adj).sum(-1);dt=(np.datetime64(d[-1])-np.datetime64(d[start])).astype(int)
r0=np.expm1(net*365.2425/dt)
rows=[]
for g,q in gr.items():
 for i,j in pairs:
  delta=net[q,i]-net[q,j]
  rows.append([g,names[i],names[j],len(delta),((on[q,i]+on[q,j])>0).sum(),med(r0[q,i]),med(r0[q,j]),np.expm1(med(delta)),(delta>eps).sum(),(np.abs(delta)<=eps).sum()])
save('insieme','gruppo nome ref n esposti cagr cagrRef relativo vince pari',rows)
