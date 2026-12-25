from pathlib import Path
import numpy as np,pandas as pd
W=Path('W05')
years=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-04-01')).days/365.2425
def load(a,k):return pd.read_csv(W/a/(k+'.csv.gz'),float_precision='round_trip')
D=['D'+str(k) for k in range(2,7)]
def reduce(x):return np.array([x[0],np.median(x[1:])])
def pct(x):return 100*np.expm1(x/years)
result=[];loss=[];wk=[];cad=[];chosen=[];equal=[];controls=[];incr=[];ind=[];daily={};audit=[]
for a in ['TR','USA','EU']:
 t=load(a,'conti');u=load(a,'mesi');q=load(a,'tagli');z=load(a,'settimane');c=load(a,'decisioni')
 fit=pd.read_csv(W/a/'fit.csv');aux=load(a,'audit')
 assert len(c)==5005 and c.mesi.min()>=12 and c.distanza.min()>=5
 audit.append([a,len(fit),fit.distanza.min(),len(c),c.mesi.min(),c.distanza.min(),len(aux),aux.errore.max(),t.errore.max(),len(t)])
 assert np.allclose(t.saldo,1e4*np.exp(u.iloc[:,3:].sum(1)))
 assert np.allclose(t.cagr,pct(u.iloc[:,3:].sum(1)))
 for case in t.caso.unique():
  v=t[t.caso==case];g=u[u.caso==case]
  base=v[v.modello=='R'].sort_values('id')
  Y=np.stack([g[g.modello==key].sort_values('id').iloc[:,3:].to_numpy() for key in ['R']+D])
  if case=='base':daily[a]=Y
  for key,h in v.groupby('modello',sort=False):
   h=h.sort_values('id');assert np.array_equal(h.id,base.id)
   delta=h.cagr.values-base.cagr.values;draw=h.dd.values-base.dd.values
   rel=g[g.modello==key].sort_values('id').iloc[:,3:].to_numpy()-Y[0]
   stripped=100*np.expm1(np.sort(rel)[:,:-3].sum(1))
   for w0,b0 in [('intero',slice(0,1)),('90',slice(1,None))]:
    r=h.iloc[b0]
    win=delta[b0]>1.e-7;ok=draw[b0]<=1.e-7
    result.append([a,w0,case,key,*r['cagr dd saldo investimento vol costi ordini stop durata aperta peggiore sharpe sortino'.split()].median().values,np.median(delta[b0]),np.median(draw[b0]),win.sum(),ok.sum(),(ok&win).sum(),np.median(stripped[b0])])
  for k1,k0 in [('stessa','D4'),('D5','inversa'),('WA','A'),('WB','B'),('WC','C')]:
   x,y=[v[v.modello==s].sort_values('id') for s in [k1,k0]]
   for w0,b0 in [('intero',slice(0,1)),('90',slice(1,None))]:
    dd,cc,fee=[(x[k].values-y[k].values)[b0] for k in ['dd','cagr','costi']]
    cad.append([a,w0,case,k1,k0,np.median(cc),np.median(dd),np.median(fee),((cc>1e-7)&(dd<1e-7)).sum()])
 for w0,cond in [('intero',True),('90',False)]:
  f=q[(q.id==0)==cond];w=z[(z.id==0)==cond];s=c[(c.id==0)==cond]
  loss.append([a,w0,len(f),(f.punti>1e-8).sum(),(f.punti<-1e-8).sum(),f.punti.median(),(f.delta_finale>1e-6).sum(),f.punti.min(),f.punti.max(),f.loc[f.punti>0,'sigma'].median(),f.loc[f.punti<0,'sigma'].median()])
  for k in D[:4]:
   for i,num in s[k].value_counts().items():chosen.append([a,w0,k,i,num,len(s)])
  for kk,base in [('settimanale','mensile'),('D5','inversa')]:
   gap=w[base]-w[kk];d=w[(gap>1e-8)&w.rendimento.notna()];r=d.rendimento*gap.loc[d.index]
   wk.append([a,w0,kk,(gap>1e-8).sum(),len(d),(r>0).sum(),(r<0).sum(),r.clip(lower=0).sum()/len(s),-r.clip(upper=0).sum()/len(s)])
 # Normalizzazione contabile a posteriori alla minore esposizione/volatilita' del confronto, su rendimenti giornalieri semplici netti
 for bid in sorted(c.id.unique()):
  o=np.load(W/a/str(bid)/'percorsi.npz');K=o['codici'].tolist();y=o['nav']
  rr=y[:,1:]/y[:,:-1]-1
  iv=o['esposizioni'][:,2:].mean(1)
  assert np.allclose(iv*100,t[(t.caso=='base')&(t.id==bid)].set_index('modello').loc[K].investimento,atol=1e-7)
  for key in D:
   for other in ['R','cash'+key[1],'risk'+key[1]]:
    idx=[K.index(key),K.index(other)];v=rr[idx]
    for lab,met in [('exp',iv[idx]),('vol',v.std(1))]:
     rc=v*(met.min()/met)[:,None];pv=np.c_[np.ones(2),np.cumprod(1+rc,axis=1)]
     d=100*(1-pv/np.maximum.accumulate(pv,axis=1)).max(1);ret=100*(pv[:,-1]**(1/years)-1)
     equal.append([a,'intero' if bid==0 else '90',key,other,lab,ret[0]-ret[1],d[0]-d[1],ret[0],ret[1]])
def save(n,r,cols):
 df=pd.DataFrame(r,columns=cols.split())
 df.to_csv(W/(n+'.csv'),index=False,float_format='%.8g');return df
tab=save('sintesi',result,'area gruppo caso codice CAGR DD finale investito vol costi ordini stop durata aperta peggiore Sharpe Sortino delta_CAGR delta_DD vince difende entrambi senza3')
save('riserva',loss,'area gruppo tagli perse protette punti_med rialzo_finale minimo massimo sigma_perse sigma_protette')
save('settimana',wk,'area gruppo codice riduzioni valide false protettive opportunita_mese evitate_mese')
save('frequenza',cad,'area gruppo caso sett mese delta_cagr delta_dd delta_costi entrambi')
save('scelte',chosen,'area gruppo codice scelta numero totale')
save('verifiche',audit,'area fit gap_fit decisioni mesi_min gap_val prefissi errore_prefissi errore_saldo conti')
pd.DataFrame(equal,columns='area gruppo codice contro comune delta_cagr delta_dd cagr controllo'.split()).groupby(['area','gruppo','codice','contro','comune']).median().to_csv(W/'normalizzati.csv',float_format='%.8g')
# Stesse estrazioni mensili per tutti. Mediana degli scarti appaiati per ciascuna estrazione
rng=np.random.default_rng(55052026);bands=[]
for L,B in [(6,30000),(3,10000),(12,10000)]:
 ix=((rng.integers(0,55,(B,(55+L-1)//L,1))+np.arange(L))%55).reshape(B,-1)[:,:55]
 cnt=np.zeros((B,55));np.add.at(cnt,(np.arange(B)[:,None],ix),1)
 ds=[];labs=[];obs=[]
 for a,Y in daily.items():
  b=pct(cnt@Y[0].T)
  for i,key in enumerate(D,1):
   d=pct(cnt@Y[i].T)-b
   ds.extend([d[:,0],np.median(d[:,1:],axis=1)])
   labs.extend([[a,g,key] for g in ['intero','90']])
   obs.extend(reduce(pct(Y[i].sum(1))-pct(Y[0].sum(1))))
 ds=np.array(ds).T;sd=ds.std(0,ddof=1);assert np.isfinite(sd).all() and np.allclose(ds[:,sd==0],0)
 k=np.quantile(np.abs((ds-obs)/np.where(sd>0,sd,1)).max(1),.95)
 for j,lab in enumerate(labs):
  bands.append([*lab,L,B,obs[j],obs[j]-k*sd[j],obs[j]+k*sd[j],*np.quantile(ds[:,j],[.025,.975])])
save('bande',bands,'area gruppo codice blocco repliche delta inf95 sup95 punt_inf punt_sup')
print('OK',len(tab))