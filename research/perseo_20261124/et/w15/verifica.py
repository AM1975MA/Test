from analisi import B,np,pd,A,M,L,s,LM
import hashlib
def boot(m):
 s.init(m);v=np.load(B/f'{m}_nav.npz')
 years=(s.d[s.b]-s.d[s.a]).days/365.2425
 scenarios=['base','stress1','stress2']
 rng=np.random.default_rng(20261227)
 series=np.array([v[name+'_'+sc] for name in [M,A,L] for sc in scenarios])
 ret=series[:,1:]/series[:,:-1]-1;T=ret.shape[1]
 def calc(w):
  mu=w@ret.T/T
  sh=mu*np.sqrt(252)/np.sqrt((w@(ret**2).T-T*mu**2)/(T-1))
  so=mu*np.sqrt(252)/np.sqrt(w@(np.minimum(ret,0)**2).T/T)
  cagr=np.expm1(w@np.log1p(ret).T/years)
  return np.diff(np.stack([sh,so,.5*(sh+so/1.5),cagr],axis=-1).reshape(len(w),3,3,4),axis=1)
 point=calc(np.ones((1,T)))[0];boot=[]
 for _ in range(40):
  idx=(rng.integers(T,size=(250,(T+20)//21,1))+np.arange(21))%T
  wt=np.zeros((250,T));np.add.at(wt,(np.arange(250)[:,None],idx.reshape(250,-1)[:,:T]),1.)
  boot.append(calc(wt))
 boot=np.concatenate(boot)
 sd=boot.std(0,ddof=1);t=np.abs(boot-point)/np.where(sd>1e-10,sd,np.inf)
 crit=np.quantile(t.max(axis=(1,2,3)),1-.05/3)
 for i,name in enumerate(['rev','politica']):
  for j,sc in enumerate(scenarios):
   for k,met in enumerate(['Sharpe','Sortino','score','CAGR']):
    x=point[i,j,k];radius=crit*sd[i,j,k]
    rows.append([m,name,sc,met,x,x-radius,x+radius,crit])
 h=pd.read_csv(B/f'{m}_conti.csv');tr=pd.read_csv(B/f'{m}_ordini.csv.gz')
 assert len(tr)==h.ordini.sum() and len(v.files)==len(h)
 for sc in s.scen:
  for name in [A,M,L,LM,'noSub','noS','Ridge']:
   a=h[(h.modello==name)&(h.scenario==sc)].iloc[0]
   assert abs(a.finale-v[name+'_'+sc][-1])<1e-7
   q=tr[(tr.modello==name)&(tr.scenario==sc)].groupby(['k','j']).delta.apply(lambda x:x.abs().sum())
   for (k,j),n in q.items():
    vol=s.vol[k,j]
    if n>vol or not np.isfinite(vol):events.append([m,sc,name,str(s.d[k].date()),s.tk[j],n,vol])
 if m=='TR':
  for fam in ['rev','sost']:
   for sc in scenarios:
    coal=pd.read_csv(B/f'coalizioni_{fam}_{sc}.csv')
    labels=pd.read_csv(B/'TR_singole.csv').query('famiglia==@fam and scenario==@sc')
    for i,name in enumerate(labels.modello):
     assert hashlib.sha256(v[name+'_'+sc].tobytes()).hexdigest()==coal.iloc[len(coal)-1-2**i].hash_nav
    audits.append([m,sc+' '+fam,len(coal),coal.ordini.sum(),coal.error.max()])
 audits.append([m,'conti',len(h),len(tr),h.errore.max()])
rows=[];audits=[];events=[]
for m in ['TR','USA','EU']:boot(m)
for name,values,fields in [('bande',rows,'area famiglia scenario metrica delta inf sup critico'),('audit',audits,'area tipo percorsi movimenti errore_max'),('anomalie',events,'area scenario modello data ticker quantita volume')]:
 pd.DataFrame(values,columns=fields.split()).to_csv(B/(name+'.csv'),index=False)
