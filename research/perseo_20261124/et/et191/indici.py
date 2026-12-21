"""ET191. Eseguire python et191/indici.py dal pacchetto estratto."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
H=Path(__file__).resolve().parent
P=H.parent/'tmp190'; O=H/'out';O.mkdir(exist_ok=True)
areas=['USA','EU','TR']
groups={'90':slice(90),'catalogo':slice(90,91),'40%':slice(30),'60%':slice(30,60),'80%':slice(60,90)}
L=['UNICA','F7','E14','E0013','DIN','UNICA+O_7','E0414','S11']
pairs=[(j,0) for j in range(1,8)]+[(3,2)]
def save(rows,f):
 pd.DataFrame(rows).to_csv(O/f,index=False,float_format='%.12g')
def div(a,b):
 return np.divide(a,b,out=np.full_like(a,np.nan),where=b>1e-14)
def ratios(r,k,rate):
 x=r-np.expm1(np.log1p(rate)/k)
 mu=x.mean(-1)*k
 sd=x.std(-1,ddof=1)*np.sqrt(k)
 dn=np.sqrt((np.minimum(0,x)**2).mean(-1)*k)
 return dict(Sharpe=div(mu,sd),Sortino=div(mu,dn),vol=sd,down=dn,sotto=(x<0).sum(-1),mediaExtra=mu)
def source(m):
 f=P/f'conti_{m}.npz'
 assert hashlib.sha256(f.read_bytes()).hexdigest() in (H/'INPUT.txt').read_text().split()
 z=np.load(f); a=z['nav'];ix=z['mesi'];d=z['giorni'].astype('datetime64[D]');y=z['y']
 assert list(z['labels'])==L and list(z['SC'])==['base','cost','lag','joint']
 assert np.array_equal(z['r'],np.r_[71:101,171:201,271:301,0]) and a.shape==(91,8,4,len(d))
 assert (a>0).all() and (np.diff(d).astype(int)>0).all() and len(ix)==59 and ix[-1]==len(d)-1
 assert list(z['giorni'][ix[[0,24,58]]])==['2022-01-03','2024-01-02','2026-11-02']
 b=a[...,ix];r=b[...,1:]/b[...,:-1]-1
 np.testing.assert_allclose(np.log1p(r),y[...,17:75],rtol=0,atol=2e-12)
 return a,ix,d,r,y
def run():
 rows=[];tests=[];monthly=[]
 for m in areas:
  a,ix,d,r,y=source(m);monthly.append(r[:,:,0,-34:])
  for h,col in [(34,9),(58,0)]:
   t=ix[-h-1];v=a[...,t:]
   cg=(v[...,-1]/v[...,0])**(365.2425/int((d[-1]-d[t]).astype(int)))-1
   dd=(1-v/np.maximum.accumulate(v,axis=-1)).max(-1)
   np.testing.assert_allclose(np.stack([cg,dd],-1),y[...,col:col+2],rtol=0,atol=2e-12)
   for freq,k,rate in [('M',12,0),('M',12,.02),('M',12,.04),('G',252,0)]:
    change=r[...,-h:] if freq=='M' else v[...,1:]/v[...,:-1]-1
    stats=ratios(change,k,rate)
    assert np.isfinite(list(stats.values())).all()
    for s,sc in enumerate(['base','cost','lag','joint']):
     for g,q in groups.items():
      u={name:x[q,:,s] for name,x in dict(**stats,CAGR=cg,DD=dd).items()}
      n=len(u['DD']);med={name:np.median(x,axis=0) for name,x in u.items()}
      common=dict(area=m,gruppo=g,mesi=h,freq=freq,soglia=rate,scenario=sc,n=n,osservazioni=change.shape[-1])
      for j,l in enumerate(L):
       rows.append(dict(**common,strategia=l,**{name:x[j] for name,x in med.items()}))
      for j,b in pairs:
       rec=dict(**common,strategia=L[j],rif=L[b]);both=np.ones(n,bool)
       for key in ['Sharpe','Sortino']:
        delta=u[key][:,j]-u[key][:,b];both&=delta>1e-12
        for label,val in zip(['delta','appaiato','vince','pari'],[med[key][j]-med[key][b],np.median(delta),(delta>1e-12).sum(),(abs(delta)<=1e-12).sum()]):rec[label+key]=val
       tests.append(dict(**rec,entrambi=both.sum()))
 assert len(rows)==len(tests)==3840
 save(rows,'indici.csv');save(tests,'confronti.csv')
 frame=pd.DataFrame(rows);save(frame.query("mesi==34 and freq=='M' and soglia==0 and scenario=='base' and gruppo in ['90','catalogo']"),'principale.csv')
 return np.array(monthly)
def bootstrap(a):
 # Stessi campioni in tutte le aree e per tutti i conti. Nessun ricampionamento dei panieri.
 x=a.reshape(-1,34).T.copy()
 tail=np.minimum(0,x)**2; square=x*x;rows=[]
 names=[(m,g,k,L[j],L[b]) for m in areas for g in ['90','catalogo'] for k in ['Sharpe','Sortino'] for j,b in pairs]
 for h in [6,3,12]:
  rng=np.random.default_rng(20261221+h)
  idx=((rng.integers(0,34,(4000,(34+h-1)//h,1))+np.arange(h))%34).reshape(4000,-1)[:,:34]
  freq=np.vstack([np.ones(34),[np.bincount(y,minlength=34) for y in idx]])
  values=[]
  for w in np.array_split(freq,25):
   mu=w@x/34
   sd=np.sqrt(np.maximum(0,(w@square-34*mu**2)/33))
   down=np.sqrt(w@tail/34)
   r=np.stack([div(mu*np.sqrt(12),v) for v in [sd,down]],axis=-1).reshape(len(w),3,91,8,2)
   # mediana rigida, se manca anche un solo conto il gruppo non è completo
   g=np.stack([np.median(r[:,:,:90],axis=2),r[:,:,90]],axis=2)
   values.append(np.stack([g[:,:,:,j]-g[:,:,:,b] for j,b in pairs],axis=-1).reshape(len(w),96))
  allv=np.vstack(values);obs=allv[0];sim=allv[1:]
  ok=np.isfinite(sim).all(axis=1);z=sim[ok]
  print(h,'validi',len(z),flush=True)
  sd=z.std(axis=0,ddof=1);assert (sd>1e-12).all()
  mx=(abs(z-obs)/sd).max(axis=1);q=np.quantile(mx,.95,method='higher')
  lo,hi=np.quantile(z,[.025,.975],axis=0)
  for i,key in enumerate(names):
   rows.append([h,*key,np.isfinite(sim[:,i]).sum(),len(z),obs[i],lo[i],hi[i],sd[i],q,obs[i]-q*sd[i],obs[i]+q*sd[i]])
 df=pd.DataFrame(rows,columns='blocco area gruppo indice strategia rif validiSingoli validiFamiglia delta p025 p975 sd q95 inf95 sup95'.split())
 assert len(df)==288
 save(df,'bande.csv')
if __name__=='__main__':bootstrap(run())
