import numpy as np,pandas as pd
from pathlib import Path
from conti import models,scenarios
def save(rows,name):
 pd.DataFrame(rows).to_csv('J15/'+name+'.csv',index=False,float_format='%.12g')
pred=[];rk=[];fin=[];serie={};vis=[];plans=[];health=[]
for area in ['TR','EU','USA']:
 f=pd.read_csv('private/score'+area+'.csv');r=pd.read_csv('private/rank'+area+'.csv')
 x=pd.read_csv('private/conti'+area+'.csv');plans.append(pd.read_csv('private/piani'+area+'.csv'))
 for tag,a in f.groupby('gruppo'):
  for u,sl in [('catalogo',a[a.j==90]),('panieri',a[a.j!=90])]:
   z=sl.groupby('j')
   h=z[['n','obs','ext']].sum();counts=h.median().to_dict()
   met=z.mean(numeric_only=True).drop(columns=['n','obs','ext','t','somma'])
   diff=met.b0-met.b
   pred.append(dict(area=area,gruppo=tag,tipo=u,**counts,**met.median().to_dict(),migliori=(diff>0).sum(),delta=diff.median(),minimo=((z.somma.sum()-2*(h.n-h.obs))/h.n).median(),massimo=((z.somma.sum()+2*(h.n-h.obs))/h.n).median()))
   if area=='TR' and tag=='F7':
    for col,old in [('b','b0'),('q','q0'),('amp','amp0'),('mae','mae0'),('is','is0'),('bbc','b0')]:
     serie[u+'_'+col]=(sl[old]-sl[col]).groupby(sl.t).median().values
 for u,sl in [('catalogo',r[r.j==90]),('panieri',r[r.j!=90])]:
  for col,control in [('ic','ic0'),('top','top0'),('rosa','rosa0'),('rosa0','doppio'),('x','u')]:
   k=sl.dropna(subset=[col,control]);a=k.groupby('j')[[control,col]].mean();df=a[col]-a[control]
   rk.append(dict(area=area,tipo=u,misura=col,date=k.groupby('j').size().median(),base=a[control].median(),variante=a[col].median(),delta=df.median(),vince=(df>0).sum(),cambi=sl.groupby('j').cambi.sum().median(),scambi=sl.groupby('j').sw.sum().sum(),sovrapposizione=sl.comune.mean()))
 for (method,book),a in x.groupby(['metodo','conto']):
  src=np.load('private/'+area+method+book+'.npz');nav=src['nav'];logs=np.diff(np.log(nav),axis=3)
  health.append(dict(area=area,metodo=method,conto=book,percorsi=len(a),ordini=a.ordini.sum(),maxerrore=a.errore.max(),controlli_EQ10=len(a[a.modello.isin(models[:3])]) if area=='TR' else 0))
  for s,sc in enumerate(scenarios):
   base=a[a.scenario==sc].set_index(['modello','j'])
   for b,label in enumerate(models):
    for u,sl in [('catalogo',np.array([90])),('panieri',np.arange(90))]:
     z=base.loc[label].loc[sl];row=z.median(numeric_only=True).to_dict()
     for idx in ([0,1] if b in [3,8] else [0]):
      ds=logs[sl,b,s]-logs[sl,idx,s];comp=base.loc[models[idx]].loc[sl]
      dd=z.dd-comp.dd;cg=z.cagr-comp.cagr
      om=np.sort(ds,axis=1);annual=lambda v:100*np.expm1(12*v.mean(1))
      fin.append(dict(area=area,metodo=method,conto=book,scenario=sc,modello=label,riferimento=models[idx],tipo=u,**row,dcagr=cg.median(),dDD=dd.median(),vince=(cg>1e-10).sum(),pari=(abs(cg)<=1e-10).sum(),entroDD=(dd<=.01).sum(),vince_rischio=((cg>1e-10)&(dd<=.01)).sum(),min1=np.median(annual(om[:,:-1])),meno3=np.median(annual(om[:,:-3])),positivi3=(annual(om[:,:-3])>1e-8).sum(),fuori=z.oltre.sum(min_count=1),nonconf=z.nonvalidi.sum(min_count=1)))
      if area=='TR' and method=='apertura' and book=='P' and s==0 and b!=idx:
       serie[u+'_'+label+'_'+models[idx]]=np.median(ds,axis=0)*1200
       if b==3 and idx==0:
        vis.extend(dict(tipo=u,mese=str(d)[:7],log_delta=dd) for d,dd in zip(src['dates'][:-1],np.median(ds,axis=0)))
  if area=='TR' and book=='P' and method=='apertura':
   for k in range(6):
    for u,sl in [('catalogo',[90]),('panieri',range(90))]:
     serie[u+'_effetto'+str(9+k)]=1200*np.median(logs[sl,3,0]-logs[sl,10+k,0],axis=0)
save(pred,'previsioni');save(rk,'ranking');save(fin,'economia');save(health,'audit');save(vis,'mesi')
pd.concat(plans).to_csv('J15/decisioni.csv',index=False)
pd.DataFrame(serie).to_csv('J15/J15_aggregati.csv',index=False,float_format='%.12g')
