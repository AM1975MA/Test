from pathlib import Path
import numpy as np,pandas as pd,sys
from scipy.stats import rankdata
sys.path.insert(0,'.')
from prova.rettifiche import carica
R=Path('eq16');T=Path('tmp16')
z=np.load('tmp15/prezzi.npz');days=pd.DatetimeIndex(z['dates']);names=pd.Index(z['tickers'][:-2])
s=np.load('tmp11/segnali.npz');m=s['m'];masks=s['masks'];m0=s['plans']
a=np.load('tmp12/barre.npz');o,low,high,cl,vol,div,sp,obs=np.moveaxis(a['raw'],2,0)
assert ((sp==1)|np.isnan(sp)).all()
pc=a['pc'];op=pd.DataFrame(np.where((o>0)&(pc>0),o,np.nan)).ffill().values
div=np.nancumsum(div,axis=0)
meta=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[names]
raw=carica('TR');assert np.array_equal(raw['names'],names)
hist=pd.DatetimeIndex(raw['dates']);off=hist.get_loc(days[0]);valid=np.isfinite(raw['close'])
cnt=np.vstack([np.zeros((1,len(names))),np.cumsum(valid[1:]&valid[:-1],axis=0)])
date0=pd.to_datetime(meta.listing_first_date).to_numpy()
def pre(k):
 i=k+off
 return (cnt[i-1]-cnt[i-127]>=100)&valid[i-1]&(pc[k]>0)&(o[k]>0)&(np.isnat(date0)|(date0<=days[k].to_datetime64()))
def ret(k,l):return (op[l]+div[l]-div[k])/op[k]-1
def dist(v):return [len(v),np.mean(v),np.median(v),np.mean(v>0),np.quantile(v,.9),np.mean(np.sort(v)[-int(np.ceil(len(v)*.1)):]),np.std(v)]
u=np.load('tmp201/piani_TR.npz');ix=u['ix'];r=u['r'][:91];ids=u['ids'][:91,4];assert (masks==np.vstack([np.ones(len(names),bool),np.load('et182/disegno/mask_TR.npy')])[r]).all()
eligible=np.array([pre(k) for k in m[:-1]])
common=eligible.all(0);initial=eligible[0]
print('n',eligible.sum(1),'costante',sum(common))
base=np.array([ret(k,l) for k,l in zip(m[:-1],m[1:])]);assert np.isfinite(base[eligible]).all()
print('estremi',base[eligible].min(),base[eligible].max())
q=z['O'][:,:-2];rob=q[m[1:]]/q[m[:-1]]-1
# Prima coppia di X portata alla formazione successiva. Rendimenti misurati alle aperture di calendario.
pair=np.zeros((91,82));pct=pair.copy();hit=pair.copy();ps=[]
for t,(k,l) in enumerate(zip(m0,np.r_[m0[1:],m[-1]])):
 a0=ids[:,k];assert a0.max()<1848
 v=ret(k,l);vt=ret(k,m[t+1]);e=pre(k)
 p1=vt[a0].mean(1);p2=v[a0].mean(1)
 pair[:,t]=p1
 if t<81:pair[:,t+1]=(1+p2)/(1+p1)-1
 if t>0:pair[:,t]=(1+p1)*(1+carry)-1
 if t<81:carry=(1+p2)/(1+p1)-1
 for j,mask in enumerate(masks):
  f=np.sort(v[e&mask]);ranks=np.searchsorted(f,v[a0[j]],side='right')/len(f);pct[j,t]=ranks.mean();hit[j,t]=np.mean(ranks>=.9)
  if j==90:
   for i,rank in zip(a0[j],ranks):ps.append([days[k],days[l],names[i],meta.symbol.iloc[i],v[i],rank,e[i]])
assert np.isfinite(pair).all()
pd.DataFrame(ps,columns='inizio fine isin ticker rendimento percentile ammesso_benchmark'.split()).to_csv(T/'scelti.csv',index=False)
data={}
for tag in 'HKCA':
 h=np.load('tmp15/'+tag+'_P_0.npz');j,b,sc=h['key'].T
 for n,label in enumerate(['UNICA','X','UO']):
  keep=(b==n)&(sc==0);assert np.array_equal(j[keep],np.arange(91))
  data[tag+label]=np.expm1(np.diff(np.log(h['nav'][keep]),axis=1))
data.update(coppia=pair)
rt=list(data);mon=[];annual=[];tick=[]
for j,mask in enumerate(masks):
 for t in range(82):
  e=mask&eligible[t];v=base[t];mon.append([r[j],str(days[m[t]].to_period('M')),*[a[j,t] for a in data.values()],*dist(v[e]),v[common&mask].mean(),rob[t,e].mean(),v[e&initial].mean(),pct[j,t],hit[j,t],np.sum(e&~(o[m[t+1]]>0))])
cols='n EW mediana positivi p90 top10 sigma'.split()
df=pd.DataFrame(mon,columns=['id','mese']+rt+cols+['fisso','Q','iniziali','rango','hit10','riporti'])
df.to_csv(T/'mesi.csv',index=False)
perf=rt+['EW','fisso','Q','iniziali']
for t in range(0,82,12):
 for h in sorted(set([min(82,t+12),t+10])):
  label='anno' if h==min(82,t+12) else '10m'
  v=ret(m[t],m[h]);idx=np.flatnonzero(eligible[t]);assert np.isfinite(v[idx]).all()
  if label=='anno':
   tick.extend([[2020+t//12,names[i],meta.symbol.iloc[i],v[i],common[i]] for i in idx])
  for j,mask in enumerate(masks):
   g=df.iloc[82*j+t:82*j+h];annual.append([r[j],2020+t//12,h-t,label,*((1+g[perf]).prod()-1),*dist(v[eligible[t]&mask]),g.rango.mean(),g.hit10.mean(),g.riporti.sum()])
pd.DataFrame(tick,columns='anno isin ticker rendimento comune'.split()).to_csv(T/'ticker.csv',index=False)
a=pd.DataFrame(annual,columns=['id','anno','mesi','finestra']+perf+['n','media','mediana','positivi','p90','top10','sigma','rango','hit10','riporti'])
a.to_csv(T/'annuali.csv',index=False)
def summary(d,label,group):
 x=d[d.id==0].set_index(group).drop(columns='id');y=d[d.id!=0].drop(columns='id').groupby(group).median(numeric_only=True)
 q=pd.concat([x,y],keys=['catalogo','mediana90'],names=['campione']).reset_index()
 q.to_csv(R/(label+'.csv'),index=False);return q
z1=summary(a[a.finestra=='anno'].drop(columns='finestra'),'annuali',['anno'])
summary(df,'mensili',['mese'])
print(z1[['campione','anno','n','HX','EW','media','mediana','positivi','p90','top10','coppia','rango','hit10','riporti']].round(4).to_string(index=False))
