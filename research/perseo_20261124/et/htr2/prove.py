from comune import *
import json,time
assert __debug__
def exit5(e,y,s,t,lot,fr,kind):
 # Replica lo scenario di vendita G7 su 82 finestre, prima di ogni apertura.
 ends=e['mo'][1:];st=ends-4
 sub=np.searchsorted(st,s);ii=(sub<len(st))&(s==st[np.minimum(sub,len(st)-1)])
 q=lot[ii].copy();j=t[ii];b=s[ii];used=e[kind]
 for i in range(5):
  k=b+i
  cap=np.minimum(used[k,j],e['vol'][k,j])
  left=np.where(active(cap)&e['ok'][k,j],np.floor(fr*cap),0)
  q-=np.minimum(q,left)
 value=q*e['op'][b+4,j];v=np.bincount(sub[ii],weights=value,minlength=len(st))
 return v,y[st]
def stop_info(tr,n):
 k,j,typ,old,want,req,act,used,px,urg=tr.T
 starts=np.flatnonzero(typ==3)
 wait=[];openend=0
 for h in starts:
  if act[h]==old[h]:wait.append(0);continue
  ended=False
  for i in range(h+1,len(tr)):
   if j[h]!=j[i]:continue
   assert urg[i]==1 and typ[i]==2 and k[i]>k[h]
   if act[i]==old[i]:
    wait.append(int(k[i]-k[h]));ended=True;break
  if not ended:openend+=1
 return dict(stop=len(starts),stop_parziali=int(((act<old)&(typ==3)).sum()),chiusi_entro_5=sum(d<=5 for d in wait),oltre5_chiusi=sum(d>5 for d in wait),attesa_massima=max(wait,default=0),aperti_finali=openend)
def summary(e,g,model,sc,case,extra=0.):
 lag,fr,cost,slip=scens[sc];n,N=e['n'],e['N']
 label=case+('_10pb' if extra else '')
 kind='Q' if 'Q' in case else ('W' if case=='W' else 'med')
 y,o,tr=run(e,model,sc,case,extra)
 if label=='G7':exact(y,o,book,sc+model)
 cash,rights,val,s,t,lot,err=audit(e,o,y)
 v,pre=exit5(e,y,s,t,lot,fr,kind)
 k=o[:,0].astype(int);j=o[:,1].astype(int);a=tr[:,6]>0
 np.testing.assert_array_equal(tr[a,:2],o[:,:2])
 np.testing.assert_array_equal(tr[a,6],abs(o[:,2]))
 np.testing.assert_array_equal(tr[a,2]==3,o[:,5].astype(bool))
 assert (np.abs(o[:,4]-1-np.abs(o[:,2]*o[:,3])*cost)<1.e-7).all()
 if 'D' in case:assert not o[:,5].any()
 assert (tr[a,7]+tr[a,6]<=np.floor(fr*np.minimum(e[kind][k,j],e['vol'][k,j]))).all()
 buy=o[:,2]>0
 assert (o[buy,3]<=1.02*e['pc'][k[buy],j[buy]]+1.e-8).all()
 if 'P' in case:
  assert (tr[a][buy,3]+o[buy,2]<=e['caps'][fr,kind][k[buy],j[buy]]).all()
 stops=stop_info(tr,n)
 ref=book[sc+model];different=np.flatnonzero(abs(y-ref)>1.e-7)
 mo=e['mo'];r=np.diff(np.log(y[mo]));r0=np.diff(np.log(ref[mo]));diff=r-r0
 put=dict(area=m,gruppo=g,modello=model,scenario=sc,prova=label)
 if g=='FULL':
  tag='_'.join([m,model,sc,label]);logs[tag]=y
  ev=s==n-1
  for j0,q0 in zip(t[ev],lot[ev]):hold.append(dict(**put,id=j0,q=q0))
  for k0,rv,nv in zip(mo[1:],v,pre):details.append(dict(**put,fine=str(e['days'][k0])[:10],valore_iniziale=nv,residuo=rv))
  if m=='TR':
   if __name__=='__main__' and label in ['QDP','G7'] and sc in ('s1','c1'):
    req=dict(returns=(y[1:]/y[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
    (P/'tc'/('in'+str(len(tc))+'.json')).write_text(json.dumps(req,separators=(',',':'))+'\n');tc.append(tag)
   traces[tag]=tr;traces[tag+'_eseguiti']=o
 return dict(**put,finale=y[-1],cassa=cash[-1],diritti=rights[-1],quote=val[-1],calo=100*np.min(y/np.maximum.accumulate(y)-1),esposizione=100*np.mean(val/y),costi=o[:,4].sum(),slittamento=(abs(o[:,3]-tr[a,8])*abs(o[:,2])).sum(),eseguiti=len(o),incomplete=(v>0).sum(),residuo_pct=100*np.mean(v/pre),ponderato_pct=100*v.sum()/pre.sum(),peggiore_pct=100*np.max(v/pre),primo_scarto=str(e['days'][different[0]])[:10] if len(different) else '',scarto_max=err,senza_migliori3_pct=100*np.expm1(diff.sum()-np.maximum(np.sort(diff)[-3:],0.).sum()),**stops)
if __name__=='__main__':
 start=time.time();tot=[];hold=[];details=[];logs={};tc=[];traces={}
 for m in ['TR','USA','EU']:
  e=area(m,True)
  for g in groups:
   book=state(e,g)
   for model in ['Z','I150']:
    for sc in scens:
     for kind in ['G7','Q','D','P','QD','QP','DP','QDP']:
      tot.append(summary(e,g,model,sc,kind))
     if g=='FULL' and m=='TR':
      for kind in ['G7','QDP']:tot.append(summary(e,g,model,sc,kind,.001))
      tot.append(summary(e,g,model,sc,'W'))
   if g in ['FULL','05B','10B','15B']:print(m,g,len(tot),round(time.time()-start,1),flush=True)
  del e
 d=pd.DataFrame(tot);d.to_csv(P/'tutti.csv',index=False)
 d[d.gruppo=='FULL'].to_csv(P/'completi.csv',index=False)
 pd.DataFrame(hold).to_csv(P/'finali.csv',index=False)
 pd.DataFrame(details).to_csv(P/'uscite.csv',index=False)
 np.savez_compressed(P/'tracce_TR.npz',**traces);np.savez_compressed(P/'patrimoni.npz',**logs)
 (P/'tc'/'serie.json').write_text(json.dumps(tc))
 x=d.query("area=='TR' and gruppo=='FULL' and scenario=='c1' and modello=='Z'")
 print(x[['prova','finale','calo','esposizione','incomplete','ponderato_pct','stop','aperti_finali','attesa_massima']].round(3).to_string(index=False))
