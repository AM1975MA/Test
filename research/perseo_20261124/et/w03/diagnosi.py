from unica import *
import csv
R=Path('W03');ix=mo[27:-1]+1;st=mo[27];years=(dates[-1]-dates[st]).days/365.2425
sg=pd.read_csv(R/f'selezioni_{m}.csv')
cand=pd.read_csv(R/f'candidati_{m}.csv').set_index(['data','id'])
def original(s):return sg[sg.metodo==s][['a','b']].values.copy()
def path(ids):return np.array([cand.loc[(str(dates[j].date()),u),['a','b']].values for j,u in zip(ix,ids)],int)
P={'R':original('R'),'E':original('E'),'RC':path(['R10C']*55),'EL':path([x[:-1]+'L' for x in sg[sg.metodo=='E'].id])}
z=[];jack=[];selected=[]
def stat(v):
 x=v[st:]
 return 100*np.expm1(np.log(x[-1]/10000)/years),100*(1-x/np.maximum.accumulate(x)).max()
for key,pairs in P.items():
 diff=(pairs!=P['R']).any(1)
 for day,(i,j) in zip(ix,pairs):selected.append([m,key,dates[day].date(),i,j])
 for sc in ['base','insieme']:
  v,o,rec=run(ix,pairs,sc);g,dd=stat(v)
  z.append([m,key,sc,sum(diff),g,dd,v[-1],len(o),rec['stop']])
  if key=='E' and m=='TR' and sc=='base':
   for k in np.flatnonzero(diff):
    left=pairs.copy();left[k]=P['R'][k]
    vv,oo,_=run(ix,left);gg,ds=stat(vv)
    a,b=P['R'][k];a1,b1=pairs[k];assert a==a1
    t=ix[k]+offset
    def rho(j):return corr(lr[t-63:t,[a,j]][None,:,:])[0]
    jack.append([dates[ix[k]].date(),names[a],names[b],names[b1],rho(b),rho(b1),g-gg,dd-ds,v[-1]-vv[-1]])
  if sc=='base' and key in ('R','E'):
   # Esportazione piani e barre per LEAN, senza previsioni future.
   dest=Path('feed03')/(m+key)/'et206';dest.mkdir(parents=True,exist_ok=True)
   ids,w,mode=targets(ix,pairs,len(dates))
   unique=np.unique(ids);unique=unique[unique<c];dt=dates.strftime('%Y-%m-%d')
   zeros=np.zeros(n,int)
   cols=[dt,ids[:,0],ids[:,1],w[:,0],w[:,1],mode,zeros,np.isin(np.arange(n),ix).astype(int),q['g'],q['ud1'],q['uneg'],q['cooldown_rule'],q['recovery'].astype(int)]
   with open(dest/'U.txt','w') as fp:csv.writer(fp).writerows(zip(*[v[st:] for v in cols]))
   (dest/'isin.txt').write_text(''.join(f'W{j:04d}\n' for j in unique))
   for j in unique:
    px=book._buffers[0][st:,j]
    data=[px['open'],px['low'],px['pc'],px['observed'],book._buffers[2][st:,j]]
    with open(dest/f'W{j:04d}.csv','w') as fp:csv.writer(fp).writerows(zip(dt[st:],np.full(n,j),zeros,div[st:,j],zeros,q['gap'][st:,j],*data,*data))
   pd.DataFrame.from_records(o).assign(day=lambda x:x.day-st).to_csv(dest/'python.fills',index=False)
   pd.DataFrame({'date':dates[st:],'nav':v[st:]}).to_csv(dest/'python.csv',index=False)
if m=='TR':pd.DataFrame(jack,columns='data primo secondo alternativa rho_r rho_e contributo_pp calo_pp euro'.split()).to_csv(R/'rimozioni.csv',index=False)
pd.DataFrame(selected,columns='area metodo data a b'.split()).to_csv(R/f'coppie_{m}.csv',index=False)
pd.DataFrame(z,columns='area metodo scenario diverse cagr dd saldo ordini stop'.split()).to_csv(R/f'diagnosi_{m}.csv',index=False)
