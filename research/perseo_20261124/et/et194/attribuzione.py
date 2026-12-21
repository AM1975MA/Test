"""Ricostruzione alle aperture e contributi relativi, senza ipotizzare un nuovo ranking."""
from base import *
def minus(x,k):
 return x.sum(-1)-np.maximum(np.sort(x,axis=-1)[...,-k:],0).sum(-1)
def run():
 reports=[];aud=[];private=[];detail=[]
 for m in areas:
  z,v,ix,d=load(m);a=v[:,:,0];start=ix[24]
  ticks=z['tickers'];op=z['op'];obs=z['observed'];allowed=z['ok'];used=z['used']
  files=np.split(z['fills'],np.cumsum(z['sizes'])[:-1]);err=[];allz=[]
  for j in range(91):
   fs=files[j*4:j*4+4]
   union=np.unique(np.concatenate([f['id'] for f in fs]));p=np.searchsorted(used,union)
   assert np.array_equal(used[p],union) and allowed[j,p].all()
   price=op[:,p];n=price.shape[0]
   ls=[];neut=[]
   for b,f in enumerate(fs):
    t=f['day'].astype(int);c=np.searchsorted(union,f['id']);qty=f['qty'];cash=qty*f['price']+f['fee']
    assert obs[t,p[c]].all() and (abs(f['fee']-1-.0015*abs(qty*f['price']))<1e-8).all()
    q=np.zeros_like(price,dtype=float);np.add.at(q,(t,c),qty);np.cumsum(q,axis=0,out=q)
    flow=np.zeros_like(q);np.add.at(flow,(t,c),cash)
    nav=a[j,b]
    wealth=10000-flow.sum(-1).cumsum()[:-1]+(q[:-1]*price[1:]).sum(-1)
    # Valore prima delle operazioni all'apertura.
    prior=np.vstack([np.zeros((1,len(p))),q[:-1]*price[1:]])
    pnl=np.diff(prior,axis=0)-flow[:-1]
    x=pnl[start:]/nav[start:-1,None];r=np.diff(nav[start:])/nav[start:-1]
    scale=np.divide(np.log1p(r),r,out=np.ones_like(r),where=r!=0)
    co=(x*scale[:,None]).sum(0)
    assert (1+r[:,None]-x>0).all()
    alt=np.log1p(r[:,None]-x).sum(0)
    err.append([abs(wealth-nav[1:]).max(),abs(pnl.sum(-1)-np.diff(nav)).max(),abs(co.sum()-np.log(nav[-1]/nav[start]))])
    ls.append(co);neut.append(alt)
   row=[]
   for i,b in pairs:
    delta=ls[i]-ls[b];without=neut[i]-neut[b]
    monthly=np.diff(np.log(a[j,i,ix[24:]]))-np.diff(np.log(a[j,b,ix[24:]]))
    assert abs(monthly.sum()-delta.sum())<1.e-10
    k=delta.argmax();w=without.argmin()
    out=[delta.sum(),minus(delta,1),minus(delta,3),without[w],minus(monthly,1),minus(monthly,3)]
    row.append(out)
    private.append([m,j,names[i],names[b],ticks[p[k]],delta[k],ticks[p[w]],without[w],d[ix[24+monthly.argmax()]],monthly.max(),*out[:3],*out[-2:]])
    if j==90:
     for o in np.argsort(-delta):
      if abs(delta[o])>eps:detail.append([m,names[i],names[b],ticks[p[o]],ls[i][o],ls[b][o],delta[o],np.expm1(without[o])])
   allz.append(row)
  top=np.max(err,axis=0);assert (top<np.array([1.e-6,1.e-6,1.e-10])).all()
  aud.append([m,len(files),sum(map(len,files)),len(ticks),*top])
  for group,q in gr.items():
   for k,(i,b) in enumerate(pairs):
    out=np.array(allz)[q,k]
    reports.append([m,group,names[i],names[b],len(out),*np.expm1(med(out)),*(out>eps).sum(0),*(np.abs(out)<=eps).sum(0)])
 save('audit','area percorsi eseguiti strumenti erroreNAV errorePNL erroreLog',aud)
 save('dipendenza','area gruppo nome ref n totale etf1 etf3 neutro mese1 mese3 '+ ' '.join(s+f for s in ['vince','pari'] for f in ['Tot','ETF1','ETF3','Neutro','Mese1','Mese3']),reports)
 save('sensibilita','area j nome ref etf contributoLog etfNeutro residuoNeutroLog mese meseLog totaleLog etf1Log etf3Log mese1Log mese3Log',private,T)
 save('cataloghi','area nome ref codice logNome logRef deltaLog residuoNeutro',detail,T)
if __name__=='__main__':run()
