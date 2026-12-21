"""Seconda applicazione delle scelte, senza cambiare criterio, nelle aree e nelle condizioni di costo."""
from base183 import *
P=pd.read_csv(O/'congelato.csv');POST=pd.read_csv(O/'massimi_descrittivi.csv')
def key(n,b,tab=None):return lookup(P if tab is None else tab,n,b,3)[1]
def schedules(n):
 return {'libera':key(n,100),'lim25':key(n,25),'lim24':key(n,24),'lim23':key(n,23),'minima':key(n,0),'terzi':THIRDS,'metà':HALF,'fissa25':key('A00',25),'fissa23':key('A00',23),'expost25':key(n,25,POST),'expostMax':key(n,100,POST)}
def plans(n):
 return {'WF25':wf(P,n,25),'WFmax':wf(P,n,100),'WFterzi':THIRDS,'WFmetà':HALF}
def case(n,c):
 return (load(n,sc=c if c in SC else 'base',fx=c not in ['locale','ET182'],raw=c=='senza'),0 if c in ['ET182','gratis'] else .003)
def brief(x,d,ref,eq):
 t=stats(x,d)
 for n,y in [('UNICA',ref),('Terzi',eq)]:
  t['scarto'+n]=np.median(x-y)
  t['vince'+n]=np.mean(x>y+1e-10)
  t['diffMed'+n]=np.median(x)-np.median(y)
 return t
def main():
 rows=[];single=[];years=[];risk=[];ts=[];regional=[];bySize=[];scores=[]
 for sc in [*SC,'ET182','locale','gratis','senza']:
  u,fee=case('UNICA',sc)
  for n in RULES:
   p,_=case(n,sc); cache={}
   if sc=='base':
    for k,m in enumerate(M):
     c,d=path(p,np.eye(3)[k])
     for tag,i in IDX.items():regional.append(dict(regola=n,area=m,campione=tag,**stats(c[i],d[i])))
   for a,policy in [(0,schedules(n)),(24,plans(n))]:
    eq=path(p,THIRDS,a,fee=fee)[0]
    for k,s in policy.items():
     code=(a,str(s))
     if code not in cache:
      x=path(p,s,a,fee=fee,full=True)
      ref=path(u,s,a,fee=fee)
      cache[code]=x,ref
     (c,d,l,t,nav,post),(cu,du)=cache[code]
     dd=d-du
     tagw='|'.join('/'.join(f'{v:.5g}' for v in wt(i)) for i in ([s] if np.ndim(s)==0 else s))
     lab=dict(regola=n,scelta=k,pesi=tagw,scenario=sc)
     for tag,i in IDX.items():
      rows.append(dict(**lab,campione=tag,**brief(c[i],d[i],cu[i],eq[i]),ddDelta=np.median(dd[i]),ok1=np.mean(dd[i]<=.01000000001),rotazione=np.median(t[i].sum(1)/yrs(a,N))))
     if sc in SC:
      risk.append(pd.DataFrame(dict(regola=n,scelta=k,scenario=sc,r=R+1,cagr=c,dd=d,unica=cu,ddUnica=du,diffDD=dd)))
     if sc=='base':
      for tag,sel in IDX.items():
       for z in range(3):
        i=sel[sel//100==z]
        bySize.append(dict(**lab,campione=tag,taglia=40+20*z,**stats(c[i],d[i])))
      for j in range(0 if a==0 else 2,5):
       i=j*12-a;e=min(j*12+12,N)-a
       nav0=I[i+a]-I[a];nav1=I[e+a]-I[a]
       high=np.maximum.accumulate(nav[:,nav0:nav1+1],axis=1)
       # Attribuire l'eventuale costo del cambio di gennaio al nuovo anno.
       piece=post[:,nav0:nav1+1].copy();piece[:,-1]=nav[:,nav1]
       drop=1-(piece/high).min(1)
       ret=nav[:,nav1]/nav[:,nav0]-1
       for tag,ri in IDX.items():
        years.append(dict(**lab,campione=tag,anno=2022+j,mesi=e-i,medRend=np.median(ret[ri]),p10Rend=np.percentile(ret[ri],10),dd90=np.percentile(drop[ri],90)))
      if k in ['WF25','WFmax','WFterzi','lim25','lim23','terzi','libera','metà','fissa25','fissa23','lim24']:
       ts.append(pd.DataFrame(l,columns=DATES[I[a:-1]].strftime('%Y-%m')).assign(r=R+1,scelta=k,regola=n))
   if sc=='base' and n in ['UNICA','A00','S00','S10','B10']:print(n,flush=True)
  print(sc,flush=True)
 df=pd.DataFrame(rows);save(df,'tutti_scenari.csv.gz')
 save(df[(df.scenario=='base')&~df.scelta.str.startswith('WF')],'statiche.csv')
 save(df[(df.scenario=='base')&df.scelta.str.startswith('WF')],'temporali.csv')
 save(df[(df.campione=='verifica')&df.regola.isin(['UNICA','A00','A10','B10','S00','S10'])&df.scelta.isin(['lim25','libera','lim23','terzi','WF25','WFterzi'])],'stress.csv')
 save(pd.DataFrame(regional),'aree.csv');save(pd.DataFrame(bySize),'taglie.csv.gz')
 y=pd.DataFrame(years);save(y,'anni.csv.gz')
 save(y[y.campione.eq('verifica')&y.scelta.str.startswith('WF')],'anni_verifica.csv')
 save(pd.concat(ts,ignore_index=True),'mesi.csv.gz')
 h=pd.concat(risk,ignore_index=True)
 save(h,'conti.csv.gz')
 a=h.pivot(index=['regola','scelta','r'],columns='scenario',values='diffDD').max(axis=1).reset_index(name='aggravio')
 g=[]
 for tag,i in IDX.items():
  for (n,k),v in a[a.r.isin(i+1)].groupby(['regola','scelta']):
   g.append([n,k,tag,len(v),np.sum(v.aggravio<=.01000000001),np.median(v.aggravio)])
 save(pd.DataFrame(g,columns='regola scelta campione n entro_1pp med_peggioramento'.split()),'limite_UNICA.csv')
 # Verifica indipendente delle 1.260 celle della griglia per tutte le scelte statiche registrate nel conto.
 f=pd.read_csv(O/'frontiera_fissata.csv').set_index(['group','budget'])
 for r in df[df.scenario.eq('base')].itertuples():
  b={'libera':100,'lim25':25,'lim24':24,'lim23':23,'minima':0}.get(r.scelta)
  if b is not None:
   a=f.loc[(r.regola,b)]
   for k in ['med','dd90','p10','both']:assert abs(a[k+'_'+r.campione]-getattr(r,k))<1e-9
 print('Verifica griglia e conti superata.')
if __name__=='__main__':main()
