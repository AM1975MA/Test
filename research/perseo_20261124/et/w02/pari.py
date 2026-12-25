"""Confronto 50/50 con quantità pianificate dalla chiusura precedente."""
from pathlib import Path
import numpy as np,pandas as pd,csv
R=Path('W02');D=Path('dati02');D.mkdir(exist_ok=True)
sg=pd.read_csv(R/'segnali.csv',parse_dates=['data','noto']);assert (sg.noto<sg.data).all()
S=[];C=[];O=[];L=[];P=[]
for m in ['TR','USA','EU']:
 t=m=='TR'
 a=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');nm=a['names'];c=len(nm)
 z=np.load('tmp12/prices_'+m+'.npz');dt=pd.DatetimeIndex(z['dates']);n=len(dt);i=pd.DatetimeIndex(a['dates']).get_loc(dt[0])
 assert np.array_equal(a['dates'][i:i+n],dt.values) and np.array_equal(nm,z['tickers'][:-2])
 if t:
  b=np.load('conto_TR/barre.npz');op,lo,hi,close,vol,div,sp,obs=np.moveaxis(b['raw'],2,0)
  div=np.nan_to_num(div);valid=(op>0)&np.isfinite(op)&(obs==1)
  prev=np.vstack([np.full(c,np.nan),close[:-1]])
 else:
  op=a['open'][i:i+n];prev=a['close'][i-1:i+n-1];valid=(op>0)&np.isfinite(op);div=np.zeros_like(op)
 mark=pd.DataFrame(np.where(valid,op,np.nan)).ffill().fillna(1).values
 ref=pd.DataFrame(np.where(prev>0,prev,np.nan)).ffill().fillna(1).values
 mo=np.flatnonzero(~dt.to_period('M').duplicated())
 def simulate(label,ix,pair,start,sc):
  impact=.003 if sc in ('caro','insieme') else .0015;lag=int(sc in ('ritardo','insieme'))
  st=mo[start];cash=10000.;reserve=0.;pos={};nav=[];orders=[];skips=cuts=excess=0
  plans=dict(zip(ix+lag,pair));assert len(plans)==len(ix)
  for k in range(st,n):
   reserve+=sum(div[k,j]*u for j,u in pos.items());value=cash+sum(mark[k,j]*u for j,u in pos.items());nav.append(value+reserve)
   if k not in plans or k==n-1:continue
   p=plans[k];assert len(set(p))==2
   yesterday=cash+sum(ref[k,j]*u for j,u in pos.items())
   want={j:(.5*yesterday/ref[k,j] if np.isfinite(prev[k,j]) and prev[k,j]>0 else pos.get(j,0.)) for j in p}
   for j in p:
    if not (np.isfinite(prev[k,j]) and prev[k,j]>0):skips+=1
   units=lambda q:float(np.floor(q)) if t else round(q,10)
   delta={j:units(want.get(j,0))-pos.get(j,0.) for j in sorted(set(p)|set(pos))}
   for j in sorted(delta,key=lambda j:(delta[j]>=0,min(0,delta[j])*ref[k,j],j)):
    u=delta[j]
    if abs(u)<1e-8:continue
    if not valid[k,j]:skips+=1;continue
    px=mark[k,j]
    if u<0 and cash-u*px*(1-impact)<1:skips+=1;continue
    if u>0:
     cap=units(max(0,(cash-1-1.e-8)/(px*(1+impact+(.05 if t else 0)))))
     if cap<u-1.e-8:cuts+=1
     u=min(cap,u)
    if abs(u)<1.e-8:continue
    cost=1+abs(u*px)*impact;cash-=u*px+cost;pos[j]=pos.get(j,0.)+u
    if t and abs(u)>np.nan_to_num(vol[k,j]):excess+=1
    if abs(pos[j])<1e-8:del pos[j]
    assert cash>-.00001,(m,sc,label,dt[k],cash,px,u,delta)
    orders.append([m,label,sc,k-st,dt[k],j,nm[j],px,u,cost])
  nav=np.array(nav);assert nav[0]==10000 and np.all(nav>0)
  r=np.diff(np.log(nav[mo[start:]-st]));yr=(dt[-1]-dt[st]).days/365.2425
  C.append([m,label,sc,dt[st],len(r),len(ix),len(orders),sum(x[-1] for x in orders),skips,cuts,excess if t else None,nav[-1],100*np.expm1(r.sum()/yr),100*(1-nav/np.maximum.accumulate(nav)).max()])
  S.extend([[m,label,sc,str(dt[h].to_period('M')),y] for h,y in zip(mo[start:],r)]);O.extend(orders)
  if sc=='base' and start==27:
   folder=D/(m+label);folder.mkdir(exist_ok=True)
   pd.DataFrame({'date':dt[st:],'nav':nav}).to_csv(folder/'py.csv',index=False)
   with open(folder/'PARI.txt','w') as f:
    w=csv.writer(f)
    for k in range(st,n):w.writerow([dt[k].date(),*plans.get(k,[-1,-1])])
   ids=sorted(set(pair.ravel()));(folder/'isin.txt').write_text(''.join(f'W{j:04d}\n' for j in ids))
   for j in ids:
    with open(folder/f'W{j:04d}.csv','w') as f:
     csv.writer(f).writerows(zip(dt[st:].strftime('%Y-%m-%d'),np.full(n-st,j),np.zeros(n-st),div[st:,j],np.zeros(n-st),np.zeros(n-st),mark[st:,j],np.zeros(n-st),ref[st:,j],valid[st:,j].astype(int),(np.isfinite(prev[st:,j])&(prev[st:,j]>0)).astype(int)))
 for name in ['N','NR','M','R']:
  g=sg[(sg.area==m)&(sg.data>='2022-04-01')&(sg.tipo==name[0])&((sg.offset==0)|((sg.esegui==1)&(name=='NR')))]
  ix=dt.get_indexer(g.data);pair=g[['a','b']].values
  assert (ix>=0).all() and len(g[g.offset==0])==55 and ix.min()==mo[27]+1
  for sc in ['base','caro','ritardo','insieme']:simulate(name,ix,pair,27,sc)
 # Only after all autonomous plans and accounts have been generated.
 h=pd.read_csv('tmp12/'+m+'_109.csv',parse_dates=['date','known']).query("date<'2026-11-02'");assert (h.known<h.date).all()
 archived=pd.read_csv('W02/'+m+'_109.csv',parse_dates=['date','known']).query("date<'2026-11-02'")
 pd.testing.assert_frame_equal(h,archived)
 g=h[~h.date.dt.to_period('M').duplicated()];cp=pd.Index(nm).get_indexer(g[['a','b']].values.ravel()).reshape(-1,2)
 auto=np.load('tmp12/auto'+m+'.npz');ap=auto['AP']
 cm=np.load('tmp12/'+m+'_CM.npz');am=np.load('tmp12/'+m+'_AM.npz')
 ix=cm['ix'];assert np.array_equal(ix,am['ix']) and (ix>=dt.get_indexer(g.date)).all() and cp.min()>=0
 for key,pair in [('Cpre',cp),('Apre',ap),('Cpost',cm['classic']),('Apost',am['classic']),('Local',auto['AL'])]:
  simulate(key,ix,pair,0,'base')
  for k,(u,v) in zip(ix,pair):P.append([m,key,dt[k],nm[u],nm[v]])
 if t:
  p=sg[(sg.area==m)&(sg.data>='2022-04-01')&(sg.tipo=='N')&(sg.esegui==1)]
  raw=np.load('et208/f7/coppie.npz');assert np.array_equal(cp,raw['C_pre'][-1,raw['C_mensile']])
  pair=raw['C_post'][-1];ii=raw['C_ix']
  for key,cnd in [('intero',np.ones(len(ii),bool)),('soloM',raw['C_mensile'])]:simulate(key,ii[cnd],pair[cnd],0,'base')
 print(m,len(C),flush=True)
for nm,data,cols in [('pari',C,'area variante scenario inizio mesi piani ordini costi indisponibili riduzioni oltre_volume finale cagr dd'),('mesi',S,'area variante scenario mese log'),('scambi',O,'area variante scenario giorno data id ticker prezzo quantita commissione'),('coppie',P,'area variante data a b')]:
 pd.DataFrame(data,columns=cols.split()).to_csv(R/(nm+'.csv'),index=False)
