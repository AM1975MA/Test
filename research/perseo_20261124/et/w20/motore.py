"""W20. Eseguire dalla directory superiore a W20, con W19 ricostruito."""
from pathlib import Path
import sys,os,hashlib,time
import numpy as np,pandas as pd
from scipy.stats import rankdata
from itertools import product
import multiprocessing as mp
base=Path.cwd()
sys.path.insert(0,str(base/'W19'))
import conti as C, piani as P
from conti import model,conto,pesi,sel,keys,M,W,groups,U,Dist
out=base/'W20';priv=out/'privato'
fields='ids w mode br cap shock'.split()
grid=np.array(list(product([0.,.5,1.],[0.,.25,.5])))
cells=['P'+str(i)+str(j) for i in range(3) for j in range(3)]
stress={'base':(0,15,10,0.),'ritardo':(1,15,10,0.),'severo':(1,30,50,.01)}
def run(m,plan,start,end,sc='base',audit=False):
 ids,w,mode,br,cap,shock=plan
 lag,bp,slip,volume=stress[sc];dist=Dist(m,br)
 v,f,limit=C.sim(m,ids,w,mode,dist,cap,start,end,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock)
 if audit:
  er,cash=C.check(m,start,end,v,f,dist,1,lag,bp,slip,volume,m=='TR')
  return v,f,limit,er,cash
 return v,f
def vote(a):
 # a[t,modello,posto] contiene l'identità di entrambi gli ETF al lordo delle uscite.
 q=np.sort(a,axis=2);same=(q[:,:,None,:]==q[:,None,:,:]).all(-1)
 wd=1/same.sum(-1);wd/=wd.sum(1,keepdims=True)
 return {'C':np.full(a.shape[:2],1/13),'F':np.broadcast_to([1/18]*9+[1/8]*4,a.shape[:2]),'D':wd}
def finalvote(lib,alpha,cash,common):
 ids,w=lib[:2];rows=np.arange(ids.shape[1]);v=np.zeros((len(rows),cash+2))
 np.add.at(v,(rows[None,:,None],ids),w*alpha.T[:,:,None]);v[:,cash:]=0
 total=v.sum(1);names=[];weights=[]
 for _ in range(2):
  j=v.argmax(1);s=v[rows,j];names.append(np.where(s>0,j,cash));weights.append(s);v[rows,j]=-1
 w=np.array(weights).T;w*= (total/np.where(total>0,w.sum(1),1.))[:,None]
 np.testing.assert_allclose(w.sum(1),total,atol=1.e-12)
 return (np.array(names).T,w,*common)
def assembly(m,z,p):
 # Disponibilità verificata alla singola seduta anche se lo storico cambia inframese.
 ix=p['I'];cur=np.arange(z.n);hid=z.ix.searchsorted(cur,'right')-1
 assert hid.min()>=0 and np.all(z.ix[hid]<=cur)
 rid=np.maximum(0,ix.searchsorted(cur,'right')-1)
 raw=np.concatenate([np.repeat(p['pair'][rid],3,1),np.repeat(p['D'][0,hid,None,:2].astype(int),3,1),p['NO_CLUSTER'][0,hid,None,:2].astype(int)],axis=1)
 assert raw.shape==(z.n,13,2)
 return raw
def top(votes,w,fam,ticker,distinct):
 pp=[];miss=[];stats=[]
 for a,t in zip(votes,w):
  uniq=np.unique(a[a<len(ticker)])
  assert len(uniq)>=2
  s=np.array([t[(a==u).any(1)].sum() for u in uniq])
  order=uniq[np.lexsort((ticker[uniq],-np.round(s,12)))]
  x,y=order[:2];y0=y
  if distinct:y=next((k for k in order[1:] if fam[x]!=fam[k]),y)
  den=sum(t*(a<len(ticker)).sum(1));assert den>0
  pp.append([x,y]);miss.append(max(0.,1-t@((a==x)|(a==y)).sum(1)/den))
  stats.append([len(uniq),len(np.unique(np.sort(a,axis=1),axis=0)),int(y0!=y),int(fam[x]==fam[y])])
 return np.asarray(pp),np.asarray(miss),np.asarray(stats)
def meta(m,z,ix,pp):
 # Stesse misure W10, calcolate nuovamente per la coppia costruita.
 lr,l,mom,offset=C.raw[m]
 pesi.offset=offset;pesi.l=l;pesi.mom=mom
 day=np.arange(ix[0],z.n)
 p=pp[ix.searchsorted(day,'right')-1]
 rho=pesi.corr(lr[offset+day[:,None,None]-np.arange(63,0,-1)[None,:,None],p[:,None,:]])
 mode=np.zeros(z.n,'u1');mode[ix[0]:]=rho<.7
 wt=pesi.weights(ix,pp,pp,np.zeros(len(ix),bool),rho[ix-ix[0]])
 names=np.ascontiguousarray(np.where((wt[:,0]<.5)[:,None],pp[:,::-1],pp))
 u=np.maximum(wt[:,0],1-wt[:,0])
 return names,u,wt[:,1],mode
def manage(z,ix,meta,miss,tilt=1.,penalty=0.,reserve=True,trail=1,brake=False):
 n=z.n;q=z.q;names,u,res,mode=meta
 t=.5+tilt*(u-.5);info=np.c_[t,t,np.zeros(len(ix)),res]
 scale=np.ascontiguousarray(1-penalty*miss)
 ids=np.empty((n,2),'i8');w=np.empty((n,2))
 vec=[ix,names,info,q['C'],q['low_observed'],q['width'],q['recover'],model.digit('0000'),np.zeros(len(ix),'u1'),scale]
 assert all(v.flags.c_contiguous for v in vec) and ix.dtype==names.dtype==np.int64
 model.ctrail(n,z.cash+2,z.start,int(ix[0]),len(ix),*[t.ctypes.data for t in vec],trail,0,1,int(reserve),ids.ctypes.data,w.ctypes.data)
 ids[:ix[0]]=z.cash;w[:ix[0]]=0.
 return ids,w,mode,np.full(n,brake),q['g'],np.ones(n,bool)
def fit(past,coordinates=grid):
 # Una colonna di NAV per seduta, già troncata alla prima apertura del mese precedente.
 assert len(past)==10 and np.isfinite(past).all() and (past[:,0]==10000).all()
 log=np.log(past[:,-1]/10000)
 dd=-np.log((past/np.maximum.accumulate(past,axis=1)).min(1))
 obj=log[1:]-np.maximum(0,dd[1:]-dd[0])
 weights=np.exp(4*(obj-obj.max()));weights/=weights.sum()
 return weights@coordinates,obj
def cor(x,y):
 a=rankdata(np.round(x,11))-7;b=rankdata(np.round(y,11))-7
 den=np.linalg.norm(a)*np.linalg.norm(b)
 return a@b/den if den else np.nan
def pack(g,m,tag,p,pred):
 z=model.market(m);d=z.days;mo=np.flatnonzero(~d.to_period('M').duplicated())
 init,st,en=mo[27],mo[48],mo[82];cuts=mo[47:81];test=mo[48:82];ix=p['I']
 assert en==z.n-1 and (cuts<test-5).all() and (p['timing'][:,0]-p['timing'][:,1]>=5).all() and (p['timing'][:,2]>=12).all()
 assert np.array_equal(ix[-34:],test+1)
 keep=U[f'{g}_{m}_{tag}'];allowed=np.r_[keep,True,True]
 name='T123' if tag!='B' else g
 data={};audit=[];events=[];inner=[];research=[];raw=assembly(m,z,p)
 reason=W/('isolato' if tag!='B' else 'ris')/g/(m+'_'+tag+'.npz')
 old=np.load(reason);lib=C.getlib(m,p,pred)
 if tag=='B':
  for k,x in zip(fields,lib):np.testing.assert_array_equal(x,old['target_'+k])
 else:np.testing.assert_array_equal(lib[0][-1],old['target_S11'])
 assert allowed[raw[init:en]].all() and allowed[lib[0][:,init:en]].all()
 paths=[[x[j] for x in lib] for j in range(13)]
 train=np.array([run(m,a,init,cuts[-1])[0] for a in paths])
 choices=[];scores=[];last6=[]
 for i,c in enumerate(cuts):
  sub=train[:,:c-init+1]
  wins,stats=C.choice(sub,mo[27:48+i]-init)
  choices.append(wins[0]);scores.append(stats);last6.append(np.log(sub[:,-1]/sub[:,mo[41+i]-init]))
 choices=np.array(choices);scores=np.array(scores)
 np.testing.assert_array_equal(choices,old['ch'][0]);np.testing.assert_allclose(scores,old['scores'],atol=1e-11,rtol=0)
 ind=np.clip(test.searchsorted(np.arange(z.n),'right')-1,0,33)
 def blend(ch):return tuple(x[ch[ind],np.arange(z.n)] for x in lib)
 plans={'R':paths[0],'G':blend(choices),'RINVIO':blend(np.r_[choices[0],choices[:-1]]),'C':C.ensemble(lib,z.cash)}
 vts=vote(raw)
 for code in ('F','D'):plans[code]=finalvote(lib,vts[code],z.cash,plans['C'][2:])
 tck=z.q['tickers'][:-2];tab=P.allcat[P.allcat.market==m];assert np.array_equal(tab.ticker,tck)
 fam=tab.family.to_numpy()
 meta0=meta(m,z,ix,p['pair'][:,0]);zero=np.zeros(len(ix))
 for nm,mt in [('R',meta0)]:
  for x,y in zip(manage(z,ix,mt,zero),plans[nm]):np.testing.assert_array_equal(x,y)
 forms={'R':p['pair'][:,0]};summary={}
 for lab,key in [('V13','C'),('V2','F'),('VD','D'),('L','F')]:
  pp,miss,stats=top(raw[ix],vts[key][ix],fam,tck,lab=='L')
  forms[lab]=pp;summary[lab]=(miss,stats)
  meta1=meta(m,z,ix,pp)
  plans[lab]=manage(z,ix,meta1,miss)
 # L è l'ultima coppia del ciclo.
 for prefix,mt in [('R',meta0),('L',meta1)]:
  for lab,opts in [('PARI',dict(tilt=0.)),('NORES',dict(reserve=False)),('TRAIL',dict(trail=2)),('FRENO',dict(brake=True)),('DIFESE',dict(trail=2,brake=True))]:
   plans[prefix+'_'+lab]=manage(z,ix,mt,zero,**opts)
 for lab,(tilt,pen) in zip(cells,grid):plans[lab]=manage(z,ix,meta1,miss,tilt,pen)
 for x,y in zip(plans['P20'],plans['L']):np.testing.assert_array_equal(x,y)
 av=[train[0]];prefix=0
 for lab in cells:
  v,f=run(m,plans[lab],init,cuts[-1])
  assert f['day'].max()<cuts[-1]
  for cut in cuts[[0,17]]:
   alt,h=run(m,plans[lab],init,cut)
   np.testing.assert_array_equal(v[:len(alt)],alt);np.testing.assert_array_equal(f[f['day']<cut],h);prefix+=1
  av.append(v)
 av=np.array(av);data['train']=av;data['train13']=train;data['scores']=scores
 a=np.full(len(ix),.5);b=np.full(len(ix),.25)
 for i,c in enumerate(cuts):
  v=av[:,:c-init+1].copy();(aa,bb),obj=fit(v)
  future=av.copy();future[:,c-init+1:]=np.nan
  ab2,testobj=fit(future[:,:c-init+1]);np.testing.assert_array_equal(obj,testobj)
  assert 0<=aa<=1 and 0<=bb<=.5 and c<ix[-34+i]
  a[-34+i],b[-34+i]=aa,bb
  inner.append([name,m,str(d[test[i]].date()),str(d[c].date()),str(d[ix[-34+i]].date()),test[i]-c,aa,bb,*obj])
 plans['A']=manage(z,ix,meta1,miss,a,b)
 data.update(ix=ix,month=mo[48:83]-st,dec=choices,dates=d[st:en+1].values,coeff=np.c_[a,b],init=init,start=st,cuts=cuts,raw=raw[ix],gap=miss)
 # Risultati esterni solo dopo avere congelato le 34 decisioni.
 single=[]
 for k,sing in zip(keys,paths):
  v,f=run(m,sing,st,en)
  if tag=='B':
   np.testing.assert_array_equal(v,old[k]);np.testing.assert_array_equal(f,old[k+'_ord'])
  single.append(v);data[k+'_ord']=f
 single=np.array(single);data['single']=single
 ratio=single[:,mo[48:83]-st];monthly=np.diff(np.log(ratio),axis=1)
 y=(d[en]-d[st]).days/365.2425
 for lab,plan in plans.items():
  ids,w=plan[:2];assert allowed[ids[st:en]].all() and (w>=0).all() and w.sum(1).max()<=1+1e-10
  for key,val in zip(fields,plan):data[lab+'_'+key]=val[st:en]
  for sc in stress:
   if sc!='base' and lab not in ['R','G','C','F','D','L','A','P11','V13','V2','VD','R_DIFESE','L_DIFESE']:continue
   v,f,lim,er,cash=run(m,plan,st,en,sc,True)
   assert keep[f['id']].all()
   if sc=='base' and lab in ['R','G','C','A','L','D','F']:
    c=test[17];v2,f2=run(m,plan,st,c)
    np.testing.assert_array_equal(v[:len(v2)],v2);np.testing.assert_array_equal(f[f['day']<c],f2);prefix+=1
   if sc=='base' and lab in ('R','G','C') and (lab!='R' or tag=='B'):
    key=keys[0] if lab=='R' else lab
    np.testing.assert_array_equal(v,old[key]);np.testing.assert_array_equal(f,old[key+'_ord'])
   key=lab if sc=='base' else lab+'_'+sc
   data[key]=v;data[key+'_ord']=f
   r=v[1:]/v[:-1]-1;vy=v[mo[[48,60,72,82]]-st];dd=100*(v/np.maximum.accumulate(v)-1).min()
   audit.append([name,m,sc,lab,100*((v[-1]/10000)**(1/y)-1),dd,v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),lim,er,cash,*list(100*(vy[1:]/vy[:-1]-1))])
 old.close()
 for i,c in enumerate(choices):
  begin=test[i];end=mo[49+i];v=data['G'];prev=choices[max(0,i-1)]
  u,r=begin-st,end-st
  delta=oldret=np.nan
  if c!=prev:
   ch=choices.copy();ch[i]=prev
   alt,orders=run(m,blend(ch),st,end)
   np.testing.assert_array_equal(alt[:u+1],v[:u+1])
   np.testing.assert_array_equal(orders[orders['day']<begin],data['G_ord'][data['G_ord']['day']<begin])
   oldret=100*(alt[-1]/alt[u]-1);delta=100*(v[r]/v[u]-1)-oldret
   data['alt'+str(i)]=alt[-1];data['altord'+str(i)]=orders[orders['day']>=begin]
  perf=monthly[:,i];gscore=scores[i,2];log=scores[i,0]
  es=100*np.expm1(perf);ordered=np.sort(gscore);margin=ordered[-1]-ordered[-2]
  events.append([name,m,str(d[begin].date()),keys[prev],keys[c],int(c!=prev),100*margin,cor(gscore,perf),cor(log,perf),cor(last6[i],perf),rankdata(-np.round(perf,11))[c],es[c],np.median(es),es[0],100*(v[r]/v[u]-1),oldret,delta,int(c!=np.flatnonzero(log>=log.max()-1e-12)[0]),int(gscore[prev]>=gscore[c]-1e-12),100*(log[c]-log[prev]),100*(gscore[c]-gscore[prev]),100*(last6[i][c]-last6[i][prev])])
 # Diagnosi lorda abbinata sul periodo fra due formazioni, nessun uso nelle scelte.
 op=conto.griglia(m,m=='TR')[0];dv=conto.griglia(m,m=='TR')[-1]
 for k,pp in forms.items():
  for j,day in enumerate(ix[-34:]):
   until=ix[-34+j+1] if j<33 else en
   pair=pp[-34+j];assert keep[pair].all()
   adj=dv[day+1:until+1,pair].sum(0) if dv is not None else 0
   gross=((op[until,pair]+adj)/op[day,pair]-1).mean()*100
   ok=conto.griglia(m,m=='TR')[3][[day,until]][:,pair].all()
   s=summary[k][1][-34+j] if k!='R' else [2,1,0,int(fam[pair[0]]==fam[pair[1]])]
   research.append([name,m,k,str(d[day].date()),gross if ok else np.nan,int(ok),int(set(pair)!=set(forms['R'][-34+j])),*(list(s)),summary[k][0][-34+j] if k!='R' else 0])
  data['form_'+k]=pp
 data.update(n_prefix=prefix)
 return data,(audit,events,inner,research)
def one(job):
 g,tag,only=job;now=time.time();result=[[],[],[],[]]
 pp={}
 for m in M:
  path=W/'piani'/g/(m+'_'+(tag if not only or only==m else 'B')+'.npz')
  with np.load(path) as a:pp[m]={k:a[k] for k in a.files}
 def provide(m,typ):return pp[m][typ],pp[m][typ+'_mode']
 model.choices=provide
 pred=model.train(('NO_CLUSTER',0))
 if tag=='B':np.testing.assert_allclose(pred,np.load(W/'ris'/g/'s11_B.npy'),atol=1e-10,rtol=0)
 for m in M:
  if only and m!=only:continue
  data,rows=pack(g,m,tag,pp[m],pred)
  np.savez_compressed(priv/((g if tag=='B' else 'T123')+'_'+m+'.npz'),**data)
  for dst,src in zip(result,rows):dst.extend(src)
 print(g,tag,round(time.time()-now,2),flush=True)
 return result
if __name__=='__main__':
 assert __debug__
 C.raw={m:C.pre(m) for m in M}
 headings=['gruppo area scenario metodo CAGR maxDD saldo Sharpe ordini stop costi limitati erroreNAV cassaMin anno24 anno25 anno26','gruppo area data prima dopo cambio margine rho rhoCap rho6 rango rendimento mediana Ridge conto attesa effetto penalita pari diffCap diffScore diff6','gruppo area mese taglio formazione anticipo concentrazione prudenza '+' '.join(cells),'gruppo area metodo data lordo valido cambia nomi coppie sostituzione stessaFamiglia fuori']
 jobs=[(g,'B',None) for g in groups]+[('FULL','X123','TR')]
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
  rows=pool.map(one,jobs,chunksize=1)
 for i,name in enumerate(['conti','cambi','finestre','coppie']):
  df=pd.DataFrame([x for r in rows for x in r[i]],columns=headings[i].split())
  df.to_csv(priv/(name+'.csv'),index=False,float_format='%.13g')
 print('W20 OK',len(rows))
