from pathlib import Path
import numpy as np,pandas as pd
R=Path('eq16v')
r=dict(np.load(R/'rendimenti.npz'));sc=['base','costo','ritardo','congiunto']
a=pd.read_csv(R/'conti.csv')
t=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates'])[np.load('esecuzione/C/segnali.npz')['m']]
y=(t[-1]-t[0]).days/365.2425
def tab(n,rows,keys):
 df=pd.DataFrame(rows,columns=keys.split());df.to_csv(R/(n+'.csv'),index=False,float_format='%.12g');return df
def calc(m):return np.expm1(np.log1p(m).sum(-1)/y)
cols=['strategia','scenario','cagr','dd','sharpe','sortino','finale','ordini','costi','cassa','volume_zero','oltre_volume']
s=a[a.j==90][cols].merge(a[a.j!=90].groupby(['strategia','scenario']).cagr.median().rename('mediana').reset_index())
s.to_csv(R/'sintesi.csv',index=False,float_format='%.12g')
print(s.query("scenario=='base'")[['strategia','cagr','mediana','dd','sharpe','finale']].round(5).to_string(index=False))
annual=[]
for k,v in r.items():
 assert np.isfinite(v).all() and (v>-1).all()
 for h,name in enumerate(sc):
  d=a[(a.strategia==k)&(a.scenario==name)].sort_values('j')
  np.testing.assert_allclose(calc(v[:,h]),d.cagr,atol=1.e-10,rtol=0)
  for start,end in [(i,min(i+12,82)) for i in range(0,82,12)]+[(0,48),(48,82)]:
   z=np.prod(1+v[:,h,start:end],axis=1)
   power=365.2425/(t[end]-t[start]).days if end-start>12 else 1
   perf=z**power-1
   annual.append([k,name,t[start].date(),t[end].date(),end-start,perf[-1],np.median(perf[:-1])])
annual=tab('anni',annual,'strategia scenario dal al mesi rendimento mediana')
print(annual.query("scenario=='base' and strategia in ['U109','RA','A','R149','RC','HL']").pivot(index=['dal','al'],columns='strategia',values='rendimento').round(4))
for k in ['HL','A']:
 print(k,'ordine differenze',np.max(abs(r[k]-r[k+'ord'])))
 np.testing.assert_allclose(r[k],r[k+'ord'],atol=1.e-10,rtol=0)
rng=np.random.default_rng(16261224);N=5000
ix=((rng.integers(0,82,(N,14))[:,:,None]+np.arange(6))%82).reshape(N,-1)[:,:82]
wt=np.zeros((N,82));np.add.at(wt,(np.arange(N)[:,None],ix),1)
contrast=[];samples=[];ii=[];obs=[]
pairs=[('R149','U109'),('RA','A'),('R149','HL'),('RC','R149'),('RA','U109'),('R149','RA'),('HL','A'),('R149','A'),('RA','RA76'),('comune149','comune76'),('solo1','A'),('solo2','A'),('RC','A'),('R149','R76')]
for i,name in enumerate(sc):
 boot={}
 if i in (0,3):
  for k in r:boot[k]=np.expm1(wt@np.log1p(r[k][:,i]).T/y)
 for p,q in pairs:
  x,z=r[p][:,i],r[q][:,i]
  diff=calc(x)-calc(z);dc=diff[-1];dm=np.median(diff[:-1])
  dv=(np.log1p(x)-np.log1p(z))[-1]
  pos=np.argsort(dv)[::-1]
  def excl(n):return calc(x[-1,pos[n:]])-calc(z[-1,pos[n:]])
  row=[p,q,name,dc,dm,(diff[:-1]>1.e-12).sum(),(diff[:-1]<-1.e-12).sum(),str(t[pos[0]])[:7],excl(1),excl(3),*[np.nan]*8]
  if i in (0,3):
   u=boot[p]-boot[q];b=np.stack([u[:,-1],np.median(u[:,:90],axis=1)])
   row[10:14]=np.quantile(b,[.025,.975],axis=1).T.ravel()
   if (p,q) in pairs[:2]:samples.extend(b);ii.append(len(contrast));obs.extend([dc,dm])
  contrast.append(row)
B=np.array(samples);dev=B.std(1,ddof=1);point=np.array(obs)
crit=np.quantile(np.max(abs((B-point[:,None])/dev[:,None]),axis=0),.95)
bounds=np.stack([point-dev*crit,point+dev*crit],axis=1).reshape(-1,4)
for h,u in zip(ii,bounds):contrast[h][14:]=u
df=tab('confronti',contrast,'primo secondo scenario catalogo mediana_scarti migliori peggiori miglior_mese senza_1 senza_3 inf sup inf_med sup_med simult_inf simult_sup simult_inf_med simult_sup_med')
print(df.query("scenario=='base'")[['primo','secondo','catalogo','mediana_scarti','migliori','senza_3','simult_inf','simult_sup']].round(4).to_string(index=False))
cover=np.load(R/'coppie.npz')['copertura'];common=(np.load(R/'copertura76.npy')==2)&(cover==2)
rows=[]
for j in [90,*range(90)]:
 rows.append([j,*np.bincount(cover[j],minlength=3),common[j].sum()])
tab('copertura',rows,'j nessuno uno due due_comuni')
for i,name in enumerate(sc):
 print(name,'scarti catalogo')
 for tag in ['solo1','solo2','RA']:
  print(tag,calc(r[tag][-1,i])-calc(r['A'][-1,i]))
print('simulazioni',len(a),a.ordini.sum(),a.errore.max())
