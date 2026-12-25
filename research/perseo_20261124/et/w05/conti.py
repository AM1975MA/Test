from motore import *
import sys,time,gzip
from multiprocessing import get_context
P=Path('W05')/m;T=Path('et209')/('' if m=='TR' else m)
Z=np.load(P/'segnali.npz')
pairs,I,E,ticks,month,bids,W,S=[Z[x] for x in 'pairs I E ticks month ids w S'.split()]
j0=len(I)-55;ix=I[j0:];start=mo[27];assert np.array_equal(ix,mo[27:-1]+1)
years=(dates[-1]-dates[start]).days/365.2425
fix='R F75 F90 N Lin V15 V18 V21 A B C WA WB WC'.split()
groups=[[0,1,2,3,4],[0,5,6,7],[0,8,9,10],[0,11,12,13]]
da=np.arange(n);tday=np.maximum(0,np.searchsorted(ticks,da,'right')-1)
mday=np.maximum(0,np.searchsorted(I,da,'right')-1)
mt=ticks.searchsorted(I)
ref=pd.read_csv(T/'conti.csv.gz').query("modello=='R' and gestione=='U' and scenario=='base'").set_index('paniere')
def make(b):
 s=S[:,b];rho=s[mt,0];sigma=s[:,2]
 r=np.where(rho>=.8,.5,1.);R=r[month];st=1-.25*s[:,5]
 def vol(v):return np.where(np.isfinite(sigma)&(sigma>0),np.minimum(1,v/np.maximum(sigma,1e-10)),R)
 af=[r,np.where(r<1,.75,1.),np.where(r<1,.90,1.),np.ones(len(I)),np.where(np.isfinite(rho),np.clip(1-(rho-.7)/.6,.5,1.),1.)]
 weekly=[st,np.minimum(st,vol(.18)),np.minimum(st,R)]
 af.extend(t[mt] for t in [vol(.15),vol(.18),vol(.21),*weekly])
 fac=np.concatenate([np.array(af)[:,mday],np.array(weekly)[:,tday]])
 assert fac.shape==(14,n) and np.min(fac)>0 and np.max(fac)<=1
 return fac,sigma[tday]
def base(k,b):
 pp=pairs[k:,b];ii=I[k:]
 rho=corr(lr[offset+ii[:,None,None]-np.arange(63,0,-1)[None,:,None],pp[:,None,:]])
 v=weights(ii,pp,pp,np.zeros(len(ii),bool),rho)
 assert np.allclose(v[:,0],W[k:,b]) and np.array_equal(v[:,1],S[mt[k:],b,0]>=.8)
 return targets(ii,pp,n,info=np.c_[v[:,0],np.zeros(len(ii))])
def choose(nav):
 # ogni colonna contiene un conto progressivo troncato. L'ultima apertura e' di sola valutazione
 end=nav[:,-1];dd=np.max(1-nav/np.maximum.accumulate(nav,axis=1),axis=1)
 ok=(dd<=dd[0]+1e-12)&(end>end[0]+1e-7)
 return tuple(max(g,key=lambda i:end[i] if ok[i] else -1.) for g in groups),dd
def alloc(F,vols,Y,b):
 decisions=[];stats=[];out={k:np.ones(n) for k in ['D2','D3','D4','D5','D6','stessa','inversa']+[s+str(i) for i in range(2,7) for s in ['cash','risk']]}
 for j in range(j0,len(I)):
  h=I[j];e=I[j-1];t=E[j]
  assert j-1>=12 and h-e>=5
  idx,dd=choose(Y[:,I[0]:e+1])
  # seconda lettura dai soli percorsi contabili ammessi, fine successiva sostituita da NaN
  changed=Y.copy();changed[:,e+1:]=np.nan
  assert choose(changed[:,I[0]:e+1])[0]==idx
  src=[i for i in idx if i]
  decisions.append([bids[b],dates[h],dates[e],j-1,h-e,*[fix[i] for i in idx],len(src)])
  for i in range(len(fix)):stats.append([bids[b],j,i,Y[i,e],100*dd[i]])
  # stessa usa la scelta mensile anche in lettura 5g. inversa applica la scelta 5g mensilmente
  out['stessa'][h:t]=F[idx[2]+3 if idx[2] else 0,h:t]
  out['inversa'][h:t]=F[idx[3]-3 if idx[3] else 0,h:t]
  for k,key in enumerate([*idx,-1],2):
   ff=F[key,:t] if key>=0 else np.median(F[src or [0],:t],axis=0)
   out['D'+str(k)][h:t]=ff[h:t]
   v=vols[I[0]:e];hist=ff[I[0]:e]
   out['cash'+str(k)][h:t]=hist.mean()
   budget=np.sqrt(np.nanmean((hist*v)**2))
   s=vols[h:t] if k>=5 else np.full(t-h,vols[h])
   out['risk'+str(k)][h:t]=np.where(np.isfinite(s)&(s>0),np.minimum(1,budget/np.maximum(s,1e-10)),F[0,h:t])
 return out,decisions,stats
def calc(y,r):
 a=y[start:];e=np.diff(np.log(a));ret=np.expm1(e);d=1-a/np.maximum.accumulate(a)
 z=np.arange(len(d));age=z-np.maximum.accumulate(np.where(d<1e-12,z,0))
 v=ret.std(ddof=1);dn=np.sqrt(np.mean(np.minimum(ret,0)**2))
 lrmo=np.diff(np.log(y[mo[27:]]))
 return [100*np.expm1(e.sum()/years),d.max()*100,a[-1],age.max(),age[-1],np.expm1(lrmo.min())*100,v*np.sqrt(252)*100,np.sqrt(252)*ret.mean()/v,np.sqrt(252)*ret.mean()/dn,r['esposizione']*100,r['costi'],r['ordini'],r['stop'],r['errore'],r['eccedenze'],r['blocchi']]
def worker(b):
 bid=bids[b];pp=pairs[:,b];F,vols=make(b)
 inner=base(0,b);outer=base(j0,b)
 # celle di validazione calcolate progressivamente, ultimo timestamp letto I[-2]
 Y=np.stack([run(I[:-2],pp[:-2],end=I[-2],raw=inner,scale=f)[0] for f in F])
 out,choices,valid=alloc(F,vols,Y,b)
 out={**dict(zip(fix,F)),**out}
 rows=[];logs=[];cuts=[];checks=[];week=[];paths={};ords=[];factors=[];exp={}
 def replay(f,sc='base',end=n-1):
  a=ix<end
  return run(ix[a],pp[j0:][a],sc,end=end,scale=f,raw=outer)
 for key,f in out.items():
  for sc in (['base'] if key.startswith(('cash','risk')) else ['base','insieme']+(['stress'] if whole else [])):
   y,o,r,inv=replay(f,sc);rec=calc(y,r)
   rows.append([bid,key,sc,*rec]);logs.append([bid,key,sc,*np.diff(np.log(y[mo[27:]]))])
   if key=='R' and sc=='base':
    R=y.copy();u=ref.loc[bid]
    assert abs(y[-1]-u.saldo)<1e-5 and abs(rec[1]-u.dd)<1e-7 and len(o)==u.ordini,(m,bid,rec,u)
   if sc=='base':
    paths[key]=y[start:];exp[key]=inv[start:]
    if key in ['R','D2','D3','D4','D5','D6']:
     for j in ([10,26,43] if b else range(1,len(ix))):
      e=ix[j];z,oo,_,_=replay(f,end=e)
      delta=abs(z-y[:e+1]).max()
      assert delta<1e-6 and np.array_equal(oo,o[o['day']<e])
      checks.append([bid,key,e,len(oo),delta])
    if key in ('R','N','D2','D3','D4','D5','D6'):
     a=pd.DataFrame(o);a['formula']=key;ords.append(a)
  if key in ['R','D2','D3','D4','D5','D6','stessa','inversa']:
   factors.append(f[ticks[month>=j0]])
 # effetto di una sola mancata riduzione. I criteri futuri restano congelati
 for j in range(j0,len(I)):
  h=I[j];e=E[j]
  if F[0,h]>.9:continue
  f=F[0].copy();f[h:e]=1
  y,o,r,_=replay(f)
  assert np.allclose(y[:h+1],R[:h+1],rtol=0,atol=1e-6)
  cuts.append([bid,dates[h],*S[mt[j],b,:],y[e]-R[e],100*(y[e]-R[e])/R[h],y[-1]-R[-1],calc(y,r)[1]])
 for k,h in enumerate(ticks):
  j=month[k]
  if j<j0:continue
  e=min(h+5,E[j]);a1,a2=pp[j];w=W[j,b]
  ret=100*(w*(mark[e,a1]/mark[h,a1]-1)+(1-w)*(mark[e,a2]/mark[h,a2]-1)) if ok[[h,e]][:,[a1,a2]].all() else np.nan
  week.append([bid,dates[h],out['D4'][h],out['stessa'][h],ret,out['D5'][h],out['inversa'][h]])
 dr=P/str(bid);dr.mkdir(exist_ok=True)
 np.savez_compressed(dr/'percorsi.npz',nav=np.stack(list(paths.values())),esposizioni=np.stack(list(exp.values())),codici=list(paths),fattori=factors,cod_f=['R','D2','D3','D4','D5','D6','stessa','inversa'])
 pd.concat(ords).to_csv(dr/'ordini.csv.gz',index=False)
 return rows,logs,cuts,checks,week,choices,valid
if __name__=='__main__':
 t=time.time();res=[worker(0)];print(m,'catalogo replicato',time.time()-t,flush=True)
 if len(sys.argv)>1:sys.exit(0)
 with get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
  for i,y in enumerate(pool.imap(worker,range(1,len(bids)))):
   res.append(y)
   if i%15==14:print(m,i+1,time.time()-t,flush=True)
 for j,(f,cols) in enumerate([('conti','id modello caso cagr dd saldo durata aperta peggiore vol sharpe sortino investimento costi ordini stop errore volume blocchi'),('mesi','id modello caso '+' '.join(dates[mo[27:-1]].strftime('%Y-%m'))),('tagli','id piano rho rho_neg sigma trend21 trend63 voti amp21 amp63 vol21 vol63 delta_prossimo punti delta_finale dd_senza'),('audit','id modello fine ordini errore'),('settimane','id piano mensile settimanale rendimento D5 inversa'),('decisioni','id piano fine mesi distanza D2 D3 D4 D5 ammessi'),('interni','id j metodo saldo dd')]):
  pd.DataFrame([r for a in res for r in a[j]],columns=cols.split()).to_csv(P/(f+'.csv.gz'),index=False)
 print(m,'ok',flush=True)