import segnali as s
import numpy as np
from math import floor,sqrt
def sim(g,start,end,scenario,liquid_exit=True,prudent=False):
 ids,w,mode,fixed,thresh,size=g
 lag,bp,slip,frac,real=s.scen[scenario]
 q,op,lo,pc,obs,conf,med,div,vol=s.q,s.op,s.lo,s.pc,s.obs,s.conf,s.med,s.div,s.vol
 cash=10000.;acc=0.;pos={};urgent={};gates={};cd=0
 nav=[];fills=[];events=[];last=None;exp=[];bad=[];wait=[];rate=bp/1e4
 pending={};limited=0;miss=0;rejected=0;blocked=0;over10=0
 for k in range(start,end+1):
  h=k-lag
  if div is not None:acc+=sum(num*div[k,j] for j,num in pos.items())
  gross=sum(num*op[k,j] for j,num in pos.items());val=cash+acc+gross
  nav.append(val);exp.append(gross/val)
  assert val>0 and cash>=-1.e-7 and all(num>0 for num in pos.values())
  if k==end or h<start:continue
  tar={int(j):x for j,x in zip(ids[h],w[h]) if j<s.N and x>0}
  assert sum(tar.values())<=1+1e-10
  ud,un=q['ud1'][h-1],q['uneg'][h-1]
  pg=sum(x*q['gap'][h-1,j] for j,x in tar.items())
  shock=(pg<=-.032 and ud>=.70) or (pg<=-.044 and un>=.75)
  rule=q['cooldown_rule'][h]
  if rule==1 and cd and not shock and q['recovery'][h]:cd=0
  f=1.
  if shock:f=.25;cd=3
  elif cd:f=(4-cd)*.25 if rule==2 else .25;cd-=1
  f=min(f,q['g'][h])
  for j in list(tar):
   if j in gates:
    first,deadline,level=gates[j]
    if k>=deadline or any(conf[t-3-lag,j]>=level for t in range(max(first,lag+3),k+1)):
     del gates[j]
    else:del tar[j]
   if j in urgent:tar.pop(j,None)
  used={}
  def trade(j,request,px,kind):
   nonlocal cash,limited,miss
   if not request:return
   lim=max(0,floor(frac*med[k,j])) if np.isfinite(med[k,j]) else 0
   if prudent and request>0:lim=min(lim,floor(.05*s.decile[k,j]))
   if real:lim=min(lim,floor(frac*vol[k,j]) if np.isfinite(vol[k,j]) and vol[k,j]>0 else 0)
   room=max(0,lim-used.get(j,0))
   num=min(abs(request),room) if request>0 or liquid_exit else abs(request)
   if not obs[k,j]:num=0
   if request>0:num=min(num,max(0,floor((cash-1)/(px*(1+rate)))))
   if num<abs(request):
    limited+=1;miss+=abs(request)-num
    events.append((k,j,request,num,kind,lim))
   if not num:return
   delta=num if request>0 else -num;fee=1+num*px*rate
   cash-=delta*px+fee;used[j]=used.get(j,0)+num
   pos[j]=pos.get(j,0)+delta
   assert cash>=-1e-7 and pos[j]>=0 and (not liquid_exit or used[j]<=lim)
   if pos[j]==0:del pos[j]
   fills.append((k,j,delta,px,fee,kind))
  # Un nuovo piano cancella il residuo ordinario. Le uscite da stop restano obbligatorie.
  key=(tar,f,thresh[h],size[h])
  if key!=last:
   before=cash+sum(num*pc[k,j] for j,num in pos.items())
   pending={}
   for j in sorted(pos.keys()|tar.keys()):
    if j in urgent:continue
    old=pos.get(j,0);target=floor(.95*before*tar.get(j,0)*f/pc[k,j])
    if size[h]:target=min(target,floor(.05*med[k,j]))
    if target>old and not (s.ok[k,j] and med[k,j]*pc[k,j]>=thresh[h]):
     rejected+=1;target=old
    if target!=old:pending[j]=target
   last=key
  for j in sorted(urgent):
   trade(j,-pos[j],op[k,j]*(1-slip/1e4),2)
   if j not in pos:wait.append(k-urgent.pop(j));last=None
  for j in sorted(pending,key=lambda j:(pending[j]>pos.get(j,0),j)):
   delta=pending[j]-pos.get(j,0)
   if delta>0 and not (s.ok[k,j] and med[k,j]*pc[k,j]>=thresh[h]):
    rejected+=1;del pending[j];continue
   trade(j,delta,op[k,j],0)
   if pos.get(j,0)==pending[j]:del pending[j]
  for j in sorted(pos):
   if j in urgent or not obs[k,j]:continue
   ref=pc[k,j];barrier=ref*(1-(.055 if fixed[h] else q['dist'][h,j]))
   if not (op[k,j]<=barrier or 0<lo[k,j]<=barrier):continue
   raw=min(op[k,j],barrier)
   trade(j,-pos[j],raw*(1-slip/1e4),1)
   pending.pop(j,None);last=None
   if j in pos:urgent[j]=k;blocked+=1
   else:wait.append(0)
   if mode[h]==0:cd=3
   deep=raw<=.92*ref
   gates[j]=(k+(4 if deep else 2),k+(7 if deep else 4),.5*(ref+raw))
  for j,num in used.items():
   v=vol[k,j]
   if not np.isfinite(v) or num>v:bad.append((k,j,num,v))
   if not np.isfinite(v) or num>v*.1:over10+=1
   if real:assert num<=frac*v+1e-9
 return np.array(nav),fills,events,bad,dict(ordini=len(fills),costi=sum(x[4] for x in fills),esposizione=np.mean(exp[:-1]),rifiuti=rejected,parziali=limited,quote_richieste_inevase_cumulate=miss,stop=len(wait)+len(urgent),stop_parziali=blocked,attesa_max=max(wait,default=0),stop_pendenti=len(urgent),oltre100=len(bad),oltre10=over10,residui=len(pending))
def measures(v):
 r=v[1:]/v[:-1]-1
 sh=sqrt(252)*r.mean()/r.std(ddof=1);so=sqrt(252)*r.mean()/sqrt(np.mean(np.minimum(r,0)**2))
 return sh,so,.5*(sh+so/1.5)
