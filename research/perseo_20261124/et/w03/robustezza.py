from unica import *
R=Path('W03');ix=mo[27:-1]+1;st=mo[27];years=(dates[-1]-dates[st]).days/365.2425
sg=pd.read_csv(R/f'coppie_{m}.csv')
def pair(k):return sg[sg.metodo==k][['a','b']].values.copy()
p0=pair('R')
rows=[];logs=[];swap=[];sep=[]
def cagr(v):return 100*np.expm1(np.log(v[-1]/10000)/years)
for key in ('RC','E','EL','R'):
 p=pair(key)
 for sc in ['base','insieme']+(['stress'] if whole else []):
  v,o,rec=run(ix,p,sc);x=v[st:]
  rows.append(dict(area=m,metodo=key,scenario=sc,cagr=cagr(v),dd=100*(1-x/np.maximum.accumulate(x)).max(),saldo=v[-1],**rec))
  if sc!='base':continue
  for t,r in zip(mo[27:],np.diff(np.log(v[mo[27:]]))):logs.append([m,key,str(dates[t].to_period('M')),r])
  if key in ['E','RC']:
   for j in np.flatnonzero((p0!=p).any(1)):
    test=p.copy();test[j]=p0[j]
    vv,oo,_=run(ix,test)
    swap.append([m,key,dates[ix[j]].date(),cagr(v)-cagr(vv),cagr(vv),vv[-1]])
  if whole and key in ['R','RC','E']:
   for a in o:
    j=a['id'];k=a['day']
    if str(dates[k].date())[:7]=='2025-09':
     sep.append([key,dates[k].date(),names[j],a['quantity'],a['price'],vol[k,j],obs[k,j],a['stop'],op[k,j],lo[k,j],pc[k,j]])
pd.DataFrame(rows).to_csv(R/f'robustezza_{m}.csv',index=False)
pd.DataFrame(swap,columns='area metodo data delta senza saldo'.split()).to_csv(R/f'sostituzioni_{m}.csv',index=False)
pd.DataFrame(logs,columns='area metodo mese log'.split()).to_csv(R/f'log_extra_{m}.csv',index=False)
if whole:pd.DataFrame(sep,columns='metodo data isin quote prezzo volume osservato stop open low pc'.split()).to_csv(R/'settembre.csv',index=False)
