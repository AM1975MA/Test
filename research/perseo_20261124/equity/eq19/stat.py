"""Statistiche appaiate. Un solo vettore di mesi per tutte le strategie, maschere e attriti."""
import numpy as np,pandas as pd
from pathlib import Path
R=Path('eq19');D=Path('tmp19')
x=pd.read_csv(R/'conto.csv.gz')
y=x[x.versione=='EQ17']
t=np.load(D/'conto_mesi.npz')
def out(a,name):a.to_csv(R/(name+'.csv'),float_format='%.12g',index=False)
sc=['base','costo','ritardo','congiunto']
period=(pd.Timestamp('2026-11-02')-pd.Timestamp('2020-01-02')).days/365.2425
months=pd.period_range('2020-01',periods=82,freq='M').astype(str).to_numpy()
def table(x):
 rows=[]
 for (v,s),f in x.groupby(['versione','scenario']):
  z=f.pivot(index='j',columns='strategia',values='cagr')
  assert z.shape[0]==91 and z.index[-1]==90
  for k,g in f.groupby('strategia'):
   a=g[g.j==90].iloc[0];b=g[g.j<90];delta=z[k]-z.U109
   rows.append([v,s,k,a.cagr,a.dd,a.sharpe,a.sortino,a.finale,a.ordini,a.costi,a.rotazione,a.volume_zero,a.oltre_volume,b.cagr.median(),b.dd.median(),b.sharpe.median(),delta.iloc[-1],delta.iloc[:-1].median(),(delta.iloc[:-1]>1e-10).sum(),(delta.iloc[:-1]<-1e-10).sum()])
 return pd.DataFrame(rows,columns='versione scenario modello cagr dd sharpe sortino finale ordini costi rotazione volume_zero oltre_volume mediana dd_mediana sharpe_mediana delta_cat delta_mediana vinti persi'.split())
summary=table(x);out(summary,'sintesi')
boot=np.random.default_rng(19261224).integers(0,82,(5000,14))
ix=((boot[:,:,None]+np.arange(6))%82).reshape(5000,-1)[:,:82]
cnt=np.array([np.bincount(j,minlength=82) for j in ix])
data={k:np.log1p(t[k]) for k in t.files}
for k,r in data.items():
 for j,s in enumerate(sc):
  f=y[(y.scenario==s)&(y.strategia==k)].sort_values('j')
  np.testing.assert_allclose(np.expm1(r[:,j].sum(1)/period),f.cagr,atol=1e-10)
def pair(a,b):return np.array([a[-1]-b[-1],np.median(a[:-1]-b[:-1],axis=0)])
def annual(a):return np.expm1(a.sum(-1)/period)
trials=[];vals=[];stats=[];year=[];removed=[];loo=[];hist=[]
for i in [0,3]:
 s=sc[i];ret={k:v[:,i] for k,v in data.items()};sim={k:np.expm1(v@cnt.T/period) for k,v in ret.items()}
 for A,B in [('R149','U109'),('R149','R76'),('R149','HL'),('R149','H149'),('C149','C76'),('H149','U109'),('R76','HL')]:
  a,b=ret[A],ret[B];d=a-b
  full=pair(annual(a),annual(b))
  bt=pair(sim[A],sim[B])
  # Stessi mesi rimossi in tutti i panieri per ciascuna delle due statistiche.
  for u,tag in enumerate(['catalogo','panieri']):
   ref=d[-1] if u==0 else np.median(d[:-1],axis=0)
   top=np.argsort(-ref,kind='stable')[:3]
   def sub(idx):
    return pair(np.expm1(a[:,idx].mean(1)*12),np.expm1(b[:,idx].mean(1)*12))[u]
   drop1=np.array([sub(np.arange(82)!=j) for j in range(82)])
   if (A,B)==('R149','U109'):
    for j in range(82):loo.append([s,tag,months[j],ref[j],drop1[j]])
   stats.append([s,tag,A,B,full[u],sub(np.arange(82)!=top[0]),sub(~np.isin(np.arange(82),top)),*months[top],drop1.min(),months[drop1.argmin()],int((drop1>0).sum()),sub(slice(0,48)),sub(slice(48,None))])
   vals.append(full[u]);trials.append(bt[u])
 if i==0:
  for k,q in ret.items():
   for yr in np.arange(2020,2027):
    nav=np.expm1(q[:,np.char.startswith(months.astype(str),str(yr))].sum(1));year.append([k,yr,nav[-1],np.median(nav[:-1])])
   for j in range(82):hist.append([k,months[j],np.expm1(q[-1,j]),1e4*np.exp(q[-1,:j+1].sum()),np.median(np.expm1(q[:-1,j]))])
stats=pd.DataFrame(stats,columns='scenario perimetro modello contro differenza senza1 senza3 primo secondo terzo minimo_senza1 mese_min positivo_senza1 fino2023 dal2024'.split())
vals=np.array(vals);trials=np.array(trials);se=trials.std(1,ddof=1)
for tag,mask in [('primaria',(stats.modello=='R149')&(stats.contro=='U109')),('estesa',np.ones(len(stats),bool))]:
 crit=np.quantile((abs(trials-vals[:,None])/np.maximum(se[:,None],1e-12))[mask].max(0),.95)
 stats.loc[mask,'inf_'+tag]=(vals-crit*se)[mask];stats.loc[mask,'sup_'+tag]=(vals+crit*se)[mask]
out(stats,'contrasti');out(pd.DataFrame(year,columns=['modello','anno','catalogo','mediana']),'annuali')
out(pd.DataFrame(hist,columns=['modello','mese','rendimento','capitale','mediana']),'serie')
out(pd.DataFrame(loo,columns=['scenario','perimetro','mese','delta_log','delta_senza']),'omissioni')
g=stats[(stats.modello=='R149')&(stats.contro=='U109')]
assert len(g)==4
print(g.to_string(index=False))
print('condizione economica EQ20',g.differenza.gt(0).all())
print(summary.query("versione=='EQ17' and scenario=='base'").to_string(index=False))
