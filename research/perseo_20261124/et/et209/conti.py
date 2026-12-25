from motore import *
from multiprocessing import get_context
P=Path('et209')
z=np.load(P/'scelte.npz');M=z['models'].tolist();B=z['ids'];p=z['pairs'].transpose(2,1,0,3).copy()
ix=mo[27:-1]+1;assert np.array_equal(ix+offset,z['hs'])
start=mo[27];years=(dates[-1]-dates[start]).days/365.2425
def risk(pairs,style):
 # Dimensionamento mensile comune, prima del trail e delle altre protezioni.
 rets=lr[offset+ix[:,None,None]-np.arange(63,0,-1)[None,:,None],pairs[:,None,:]]
 if style=='P':
  w=np.full((len(ix),2),.5)
 else:
  info=weights(ix,pairs,pairs,np.zeros(len(ix),bool),corr(rets))
  w=np.c_[info[:,0],1-info[:,0]]*(1-.5*info[:,1,None])
 good=np.isfinite(rets).all(2)
 assert good.sum(1).min()>=30
 v=np.nanstd(np.where(good,(rets*w[:,None,:]).sum(2),np.nan),axis=1,ddof=1)*np.sqrt(252)
 return w,v,good.sum(1)
def measure(v):
 a=v[start:];r=np.diff(a)/a[:-1];dd=100*(1-a/np.maximum.accumulate(a)).max()
 return 100*((a[-1]/1e4)**(1/years)-1),dd,100*r.std(ddof=1)*np.sqrt(252),np.sqrt(252)*r.mean()/r.std(ddof=1),a[-1]
def worker(b):
 bid=B[b];rows=[];logs=[];ris=[];ordini=[];audit=[];daily={}
 pairs=p[b].copy();pairs[M.index('F'),:,1]=pairs[M.index('F'),:,0]
 for style in ['P','U','V']:
  raw=[];vols=[];counts=[]
  for label,pair in zip(M,pairs):
   if label=='F' and style!='P':continue
   w,v,k=risk(pair,style)
   if label=='F':w[:,0]=1;w[:,1]=0
   raw.append(w);vols.append(v);counts.append(k)
  assert np.min(vols)>0
  target=np.minimum(.20,np.min(vols,axis=0))
  j=-1
  for label,pair in zip(M,pairs):
   if label=='F' and style!='P':continue
   j+=1;mult=target/vols[j] if style!='U' else np.ones(len(ix))
   wt=raw[j]*mult[:,None];budget=vols[j]*mult
   if style!='U':assert abs(budget-target).max()<1e-12
   for h,(a1,a2),r,y,ww,nn in zip(ix,pair,vols[j],budget,wt,counts[j]):
    ris.append([bid,label,style,dates[h].date(),a1,a2,r,y,*ww,nn])
   kw=dict(style=style,scale=wt if style=='P' else mult)
   for sc in ['base','costi','ritardo','insieme','stress']:
    v,o,rec=run(ix,pair,sc,**kw)
    assert np.all(v[:start+1]==1e4)
    if bid==0 and label=='R' and style=='U':
     ref=pd.read_csv('W03/risultati_TR.csv').query("metodo=='R' and scenario==@sc").iloc[0]
     assert abs(v[-1]-ref.finale)<1e-6 and len(o)==ref.ordini
    if bid==0 and sc=='base':
     daily[style+'_'+label]=v[start:]
     for k in [12,27,42]:
      e=ix[k];z0,oo,_=run(ix[:k],pair[:k],end=e,style=style,scale=kw['scale'][:k])
      er=abs(z0-v[:e+1]).max();assert er<1e-6 and np.array_equal(oo,o[o['day']<e])
      audit.append([label,style,dates[e].date(),len(oo),er])
     od=pd.DataFrame(o);od['data']=dates[o['day']];od['isin']=names[o['id']];od['modello']=label;od['gestione']=style;ordini.append(od)
    rows.append(dict(paniere=bid,modello=label,gestione=style,scenario=sc,**dict(zip('cagr dd vol sharpe saldo'.split(),measure(v))),**rec))
    logs.append([bid,label,style,sc,*np.diff(np.log(v[mo[27:]]))])
 if bid==0:
  pd.concat(ordini).to_csv(P/'ordini.csv.gz',index=False)
  pd.DataFrame(daily,index=dates[start:]).to_csv(P/'nav.csv.gz',index_label='data')
  pd.DataFrame(audit,columns='modello gestione fine ordini errore'.split()).to_csv(P/'audit_conti.csv',index=False)
 return rows,logs,ris
if __name__=='__main__':
 t=[worker(0)];print('W03 R su 5 scenari e prefissi OK',flush=True)
 with get_context('fork').Pool(5) as pool:
  for i,r in enumerate(pool.imap(worker,range(1,len(B)))):
   t.append(r)
   if i%15==14: print(i+1,flush=True)
 for j,(f,cols) in enumerate([('conti',None),('mesi','paniere modello gestione scenario'.split()+list(dates[mo[27:-1]].strftime('%Y-%m'))),('rischio','paniere modello gestione data a b sigma_orig sigma_target w1 w2 osservazioni'.split())]):
  df=pd.DataFrame([v for a in t for v in a[j]],columns=cols);df.to_csv(P/(f+'.csv.gz'),index=False);print(f,df.shape,flush=True)
