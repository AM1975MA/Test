"""Sintesi per catalogo, mediane sui 90 panieri e differenze individuali."""
from conti import *
r=pd.read_csv(O/'conti.csv')
pairs=[(b,0) for b in range(1,9)]+[(8,1)]
yr=(pd.Timestamp('2026-11-02')-pd.Timestamp('2020-01-02')).days/365.2425
rows=[];comp=[];bands=[];paths=[];om=[]
assert len(r)==8008
for (method,book),frame in r.groupby(['metodo','conto']):
 nav=np.load(T/(book+'.npz'))['nav']
 logs=np.diff(np.log(nav),axis=-1)
 if method=='apertura':paths.append(logs[90,:,0])
 shape=(91,11,4)
 arr=lambda key:frame[key].to_numpy().reshape(shape)
 assert (arr('paniere')[90]==0).all()
 np.testing.assert_array_equal(arr('modello')[90,:,0],models)
 np.testing.assert_array_equal(arr('scenario')[0,0],scenarios)
 np.testing.assert_allclose((nav[:,:,:,-1]/10000)**(1/yr)-1,arr('cagr'),rtol=0,atol=1e-10)
 for b,s in np.ndindex(11,4):
  row=dict(metodo=method,conto=book,modello=models[b],scenario=scenarios[s])
  for key in ['cagr','dd','sharpe','sortino','finale','ordini','stop','avvisi','costi','cassa','episodi','giorni','modifiche','non_convalidati','volume_zero','oltre_volume']:
   vv=arr(key)[:,b,s]
   row[key]=vv[90];row['med_'+key]=np.median(vv[:90])
  rows.append(row)
 for b,c in pairs+[(9,1),(10,2)]:
  G=arr('cagr')[:,b]-arr('cagr')[:,c]
  D=arr('dd')[:,b]-arr('dd')[:,c]
  y=logs[:,b,0]-logs[:,c,0];sy=np.sort(y,axis=1)
  trim=np.expm1(y.sum(1)-np.maximum(sy[:,-3:],0.).sum(1))
  feb=np.expm1(y.sum(1)-y[:,73])
  passed=(G[:,0]>=.01)&(G[:,1:].min(1)>=-1e-12)&(D.max(1)<=.01+1e-12)&(trim>1e-12)
  row=dict(metodo=method,conto=book,modello=models[b],rif=models[c])
  for t,date in enumerate(pd.period_range('2020-01',periods=82,freq='M')):
   om.append(dict(**row,mese=str(date),relativo=np.expm1(y[90,t]),senza=np.expm1(y[90].sum()-y[90,t])))
  for t,sc in enumerate(scenarios):
   row['cagr_'+sc]=G[-1,t];row['dd_'+sc]=D[-1,t]
   row['mediana_'+sc]=np.median(G[:90,t]);row['vince_'+sc]=int((G[:90,t]>1e-12).sum())
  row.update(mediana_dd=np.median(D[:90,0]),vince_dd=(D[:90,0]<-1e-12).sum(),pari_dd=(abs(D[:90,0])<=1e-12).sum(),
    senza3=trim[90],senza_feb=feb[90],senza1=np.expm1(y[90].sum()-sy[90,-1]),dd_peggiore=D[-1].max(),superano=passed[:90].sum(),passa=passed[90] and row['vince_base']>=46)
  comp.append(row)
def calc(q):
 z=np.expm1(q@np.array(paths).reshape(22,82).T/yr).reshape(len(q),2,11)
 return np.column_stack([z[:,i,b]-z[:,i,c] for i in [0,1] for b,c in pairs])
base=calc(np.ones((1,82)))[0]
for L in [6,3,12]:
 rng=np.random.default_rng(20261223+L)
 ix=((rng.integers(82,size=(12000,(81+L)//L,1))+np.arange(L))%82).reshape(12000,-1)[:,:82]
 boot=calc(np.array([np.bincount(h,minlength=82) for h in ix]))
 sd=boot.std(0,ddof=1);crit=np.quantile((abs(boot-base)/np.where(sd>1.e-13,sd,np.inf)).max(1),.95)
 for j,(delta,width) in enumerate(zip(base,crit*sd)):
  b,c=pairs[j%9]
  bands.append(dict(blocco=L,conto='LP'[j//9],modello=models[b],rif=models[c],delta=delta,basso=delta-width,alto=delta+width))
for x,name in [(bands,'bande'),(rows,'sintesi'),(comp,'confronti'),(om,'omissioni')]:export(x,name)
y=pd.read_csv(O/'periodi.csv')
periods=[]
for (name,tag),g in y.groupby(['conto','periodo']):
 ref=g[g.modello=='UNICA'].set_index('paniere')
 for b in models:
  x=g[g.modello==b].set_index('paniere')
  row=dict(conto=name,periodo=tag,modello=b)
  for key in ['cagr','rendimento','dd','avvisi','ordini']:
   row[key]=x.loc[0,key];row['med_'+key]=x.drop(0)[key].median()
  dif=x.drop(0).cagr-ref.drop(0).cagr
  row.update(vince=(dif>1e-10).sum(),pari=(abs(dif)<=1e-10).sum())
  periods.append(row)
export(periods,'fasi')
print(pd.DataFrame(rows).query("scenario=='base'")[['conto','modello','cagr','dd','sharpe','sortino','med_cagr','med_dd','ordini','stop','oltre_volume','volume_zero']].round(4).to_string(index=False))
print(pd.DataFrame(comp)[['conto','modello','rif','cagr_base','dd_base','cagr_congiunto','mediana_base','vince_base','vince_dd','senza3','senza_feb','passa']].round(4).to_string(index=False))
