import sys,csv
sys.path.insert(0,'et208')
from conto.motore import *
R=Path('W02');H=np.load('et208/f7/coppie.npz')
ix=H['C_ix'];isM=H['C_mensile'];assert isM.sum()==82 and (~isM).sum()==23
rows=[];ev=[];monthly=[]
def evaluate(key,ix,pairs,ramo,info=None,sc='base',start=0,send=False,model='U-A'):
 sign=targets(ix,pairs,info=info)
 rec,nav,f=simulate(ix,*sign,model,sc,ramo)
 assert np.all(nav[:mo[start]+1]==10000.)
 x=nav[mo[start]:];yrs=(dates[-1]-dates[mo[start]]).days/365.2425
 g=100*((x[-1]/10000)**(1/yrs)-1);dd=100*(1-x/np.maximum.accumulate(x)).max()
 rows.append([key,model,sc,dates[mo[start]],len(ix),g,dd,x[-1],len(f),rec['stop'],rec['costi'],rec['eccedenze']])
 for j,r in enumerate(np.diff(np.log(nav[mo[start:]]))):monthly.append([key,model,sc,dates[mo[j+start]],r])
 if send:
  folder=Path('dataUA')/key/'et206';folder.mkdir(exist_ok=True,parents=True)
  pd.DataFrame({'date':dates,'nav':nav}).to_csv(folder/'py.csv',index=False)
  pd.DataFrame.from_records(f).to_csv(folder/'py.fills',index=False)
  ids,w,mode=sign;u=np.unique(ids);u=u[u<c]
  dt=dates.strftime('%Y-%m-%d');mask=np.isin(np.arange(n),ix).astype(int);z=np.zeros(n,int)
  cols=[dt,ids[:,0],ids[:,1],w[:,0],w[:,1],mode,z,mask,q['g'],q['ud1'],q['uneg'],q['cooldown_rule'],q['recovery'].astype(int)]
  with open(folder/'U.txt','w') as fp:csv.writer(fp).writerows(zip(*cols))
  (folder/'isin.txt').write_text(''.join(f'{names[j]}\n' for j in u))
  for j in u:
   v=book._buffers[0][:,j];p=[v['open'],v['low'],v['pc'],v['observed'],book._buffers[2][:,j]]
   with open(folder/(names[j]+'.csv'),'w') as fp:csv.writer(fp).writerows(zip(dt,np.full(n,j),hist[:,j],div[:,j],brake(ramo)[:,j],q['gap'][:,j],*p,*p))
 return g,dd,x[-1]
for tag in ['pre','post']:
 pairs=H['C_'+tag][-1];info=H['C_'+tag+'_info'][-1]
 def hist_run(label,mask,send=False):
  return evaluate(label,ix[mask],pairs[mask],'C',info[mask],send=send)
 allp=np.ones(len(ix),bool)
 a=hist_run('C'+tag,allp,tag=='post');b=hist_run('CM'+tag,isM)
 if tag=='post':assert abs(a[2]-70193.44685176238)<1e-6
 for j in np.flatnonzero(~isM):
  left=allp.copy();left[j]=False
  only=isM.copy();only[j]=True
  nm=str(dates[ix[j]].date())
  x=hist_run('meno'+tag+nm,left);y=hist_run('solo'+tag+nm,only)
  ev.append([tag,nm,*names[pairs[j]],a[0]-x[0],y[0]-b[0],a[2]-x[2],a[1]-x[1]])
sg=pd.read_csv(R/'segnali.csv',parse_dates=['data']).query("area=='TR' and data>='2022-04-01'")
for name in ['N','NR','M','R']:
 g=sg[(sg.tipo==name[0])&((sg.offset==0)|((sg.esegui==1)&(name=='NR')))]
 for model in ['U-A','UNICA']:
  for sc in ['base','costi','ritardo','insieme','stress']:
   evaluate(name,dates.get_indexer(g.data),g[['a','b']].values,'P',sc=sc,start=27,send=(model=='U-A' and sc=='base'),model=model)
for nm,data,cols in [('ua',rows,'variante modello scenario inizio piani cagr dd saldo ordini stop costi oltre_volume'),('revisioni',ev,'fase data a b effetto_pp da_sola_pp effetto_euro effetto_dd'),('ua_mesi',monthly,'variante modello scenario mese log')]:
 pd.DataFrame(data,columns=cols.split()).to_csv(R/(nm+'.csv'),index=False)
