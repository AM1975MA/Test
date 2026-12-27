"""Trasferimento W18. Eseguire dalla radice di replica con W17 disponibile."""
import os,sys,json,warnings
from pathlib import Path
for name in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[name]='1'
import pandas as pd,numpy as np
from types import SimpleNamespace as NS
R=Path.cwd();B=R/'W18';P=B/'privato';F=R/'W17/privato/FULL';C=R/'D2/inputs/Perseo_F29/frozen/corrette'
sys.path[:0]=[str(R/'W10'),str(R/'D2/et182')]
os.chdir(R/'D2')
import conto,pesi,prices,model
from ranking import feature,rank
from layers import apply,Recipe
warnings.filterwarnings('ignore',category=RuntimeWarning)
rc=json.load(open('et184/out/schema.json'))['models']|json.load(open('et184/out/ricomposte.json'))
s=(R/'W10/conto_test.py').read_text();exec(s[s.index('def check'):s.index('def verifica')])
s=(R/'W11/prova.py').read_text();exec(s[s.index('def draw'):s.index('def area')])
params=pd.read_csv(R/'rebuild/senza/param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
areas=['TR','USA','EU'];S={};Q={};G={};plans={}
src=conto.carica;origgrid=conto.griglia
def stack(a,b):return np.ascontiguousarray(np.column_stack([a[:,:-2],b,a[:,-2:]]))
def extend(m):
 q=src(m);o,lo,pc,obs,confirm,med,dv=origgrid(m,m=='TR')
 z=np.load(P/f'{m}_mercato.npz');x=z['daily'];new=z['names'];D=pd.DatetimeIndex(z['dates'])
 old=np.load(C/f'{m}.npz');hist=pd.DatetimeIndex(old['dates'])
 d=pd.DatetimeIndex(q['dates']);take=D.get_indexer(d);assert np.all(np.diff(take)==1) and take[0]>=127
 ref=old['close'][hist.get_indexer(D)]
 names=q['tickers'];N=len(names)-2;M=len(new);T=N+M
 def ffill(x):return pd.DataFrame(x).ffill().to_numpy()
 def prev(x):return pd.DataFrame(x).ffill().shift().to_numpy()
 y={};L=x[:,:,1];A=x[:,:,0];V=x[:,:,3]
 pre=prev(L)[take];a=A[take];cl=L[take];low=x[take,:,2];valid=np.isfinite(a)&(pre>0)
 bench=z['bm'];assert np.allclose(bench,ref[:,list(names).index(q['bm'].item())],equal_nan=True)
 y.update(O=np.where(np.isfinite(a),a,np.nan_to_num(pre,nan=1.)),L=np.where(np.isfinite(low),low,np.nan_to_num(pre,nan=1.)),PC=np.nan_to_num(pre,nan=1.),C=np.nan_to_num(ffill(L)[take],nan=1.),observed=valid,low_observed=np.isfinite(low),gap=np.nan_to_num(a/pre-1.))
 aux=np.load(R/f'rebuild/senza/grid_{m}d2.npz')
 calendar=pd.DatetimeIndex(aux['calendar']);sub=D.get_indexer(calendar);assert sub.min()>=0
 y2=dict(calendar=calendar,dates=d.values,close=np.column_stack([bench,L])[sub],tickers=np.array([q['bm'].item(),*new,*names[-2:]]),bm=q['bm'])
 for k in ['C','O','low_observed']:y2[k]=np.column_stack([q[k][:,list(names).index(q['bm'].item())],y[k],q[k][:,-2:]])
 prices.trail(y2);prices.brake(y2,params)
 for k in ['width','recover','dist']:
  np.testing.assert_allclose(y2[k][:,0],q[k][:,list(names).index(q['bm'].item())],atol=1.e-10,equal_nan=True)
  y[k]=y2[k][:,1:-2]
 t=q.copy();t['risk_mode']=t['risk_mode'].astype(np.uint8)
 for k,v in y.items():t[k]=stack(q[k],v)
 t['tickers']=np.r_[names[:-2],new,names[-2:]]
 Q[m]=t
 # Nominale TR, dividendi tenuti a parte. USA/EU convenzione rettificata W10.
 bn=bench[take];ok=(cl[2:]>cl[1:-1])&(cl[2:]/cl[:-2]>(bn[2:]/bn[:-2])[:,None])
 vm=pd.DataFrame(V).fillna(0.).rolling(20).median().shift().to_numpy()[take]
 if m=='TR':
  no,nc,nl,nd,sp=[x[:,:,ix] for ix in [4,5,6,7,8]]
  np0=prev(nc)[take];na=no[take];nv=np.isfinite(na)&(np0>0)
  nm=np.nan_to_num(ffill(np.where(nv,na,np.nan)),nan=1.)
  combine=lambda a,b:np.column_stack([a,b])
  G[m]=tuple(combine(g,k) for g,k in zip([o,lo,pc,obs,confirm,med,dv],[nm,nl[take],np0,nv,np.where(ok,nc[take][2:],np.nan),vm,nd[take]]))
 else:
  G[m]=(t['O'],np.where(t['low_observed'],t['L'],np.nan),t['PC'],t['observed'],stack(confirm,np.where(ok,cl[2:],np.nan)),np.column_stack([med,vm]),None)
 mo=np.flatnonzero(~d.to_period('M').duplicated())
 s=NS(m=m,q=t,N=N,M=M,T=T,D=D,d=d,n=len(d),o=take[0],mo=mo,start=mo[48],end=mo[82],new=new,
      V=V,L=L,A=A,lr=np.diff(np.log(L),axis=0,prepend=np.nan),old=ref,bm=bench,orig=np.load(F/f'{m}_conti.npz'))
 S[m]=s
 print(m,'dimensioni',N,M,flush=True)
def prepare():
 for m in areas:extend(m)
 model.loadq=conto.carica=lambda m:Q[m]
 conto.griglia=lambda m,nominale:G[m]
def near(s,h,ids,source=None):
 # Nessun utilizzo dell'apertura di esecuzione. Ritorni su date comuni alle due sedi.
 r=s if source is None else source
 last=s.D[h-1];j=s.D[:h].intersection(r.D[r.D<=last])[-253:][::-5][::-1]
 x=s.D.get_indexer(j);y=r.D.get_indexer(j)
 assert x.max()<h and r.D[y.max()]<=last
 def ret(z):return np.diff(np.log(z),axis=0)
 R=ret(s.L[x]);cand=np.isfinite(s.L[h-1])&(np.isfinite(s.L[h-63:h]).sum(0)>=57)
 if source is not None:R=R+(ret(r.bm[y])-ret(s.bm[x]))[:,None]
 out=[]
 for a in ids:
  if a>=r.N:out.append((s.T,np.nan,np.nan,0));continue
  t=ret(r.old[y,a])[:,None]
  valid=np.isfinite(R)&np.isfinite(t);n=valid.sum(0)
  pair=np.where(valid,R,np.nan);ref=np.where(valid,t,np.nan)
  u=np.nan_to_num(pair-np.nanmean(pair,0));v=np.nan_to_num(ref-np.nanmean(ref,0))
  sc=(v*v).sum(0);err=np.sqrt(((u-v)**2).sum(0)/sc)
  rho=(u*v).sum(0)/np.sqrt((u*u).sum(0)*sc)
  ok=cand&(n>=26)&np.isfinite(err)&np.isfinite(rho)
  if not ok.any():out.append((s.T,np.nan,np.nan,0));continue
  b=np.argmin(np.where(ok,err,np.inf));cand[b]=False
  out.append((b+s.N,rho[b],err[b],n[b]))
 return out
def momentum(s,h):
 month=s.D[h].to_period('M');b=s.D[:h].searchsorted(month.start_time)-1;a=s.D[:h].searchsorted((month-6).start_time)-1
 assert 0<=a<b<h
 ret=s.L[b]/s.L[a];ok=np.isfinite(ret)&np.isfinite(s.L[h-1])&(np.isfinite(s.L[h-63:h]).sum(0)>=57)
 assert ok.sum()>=2
 return s.N+np.argsort(-np.where(ok,ret,-np.inf),kind='stable')[:2]
def H(s,typ,bench=False):
 z=np.load(F/f'W_{s.m}_{typ}.npz');ix=z['ix'];prior=z['plan'][0]
 arr=prior.copy();mode=np.zeros(s.n,'u1');picks={};matching=[]
 oldplans=pd.read_csv('et12/dati/piani.csv').query("market==@s.m and date<'2026-11-02'").reset_index(drop=True)
 assert np.array_equal(ix,s.d.get_indexer(pd.to_datetime(oldplans.date)))
 first=s.d.get_loc('2022-01-03')
 for i,(k,end) in enumerate(zip(ix,np.r_[ix[1:],s.n])):
  h=k+s.o;u,v=prior[i,:2].astype(int);month=str(s.d[k])[:7]
  if k<first or max(u,v)>=s.N:arr[i,:2]=s.T;arr[i,2:4]=.5;continue
  if bench:
   if month not in picks:picks[month]=momentum(s,h)
   a,b=picks[month]
  else:
   nearest=near(s,h,[u,v]);a,b=[n[0] for n in nearest]
   for j,w in zip((u,v),nearest):matching.append([s.d[k],j,*w])
  if max(a,b)>=s.T:
   arr[i,:2]=s.T;arr[i,2:4]=.5;continue
  pp=np.array([a,b])-s.N
  l=np.log(s.L[h-127:h,pp]);o=np.log(s.A[h-127:h,pp])
  mm=np.clip(o[1:]-l[:-1],-.1,.1)+np.clip(l[1:]-o[1:],-.1,.1)
  g=mm[-63:];g=g[np.isfinite(g).all(1)];d=g[:,0].sum()-g[:,1].sum()
  w=.5 if len(g)<50 or abs(d)<1e-12 else 2/3 if d>0 else 1/3
  cv=(l[-1]-l[-1-np.array([21,63,126])]);cv=cv[:,0]-cv[:,1]
  w2=.5+np.sign(w-.5)*.25 if np.isfinite(cv).all() and min(cv[[0,2]]*np.sign(w-.5))>0 else w
  rho=pesi.corr(s.lr[np.arange(h,end+s.o)[:,None]-np.arange(63,0,-1)[None,:]][:,:,pp])
  mode[k:end]=rho<.7;cf=bool(prior[i,7]) if not bench else False
  reserve=rho[0]>=.8 and not cf and pd.notna(oldplans.trend.iloc[i])
  arr[i,:]=[a,b,w,w2,reserve,False,False,cf,*[np.nan]*4,*(l[-1]-l[-64])]
 if not bench:pd.DataFrame(matching,columns='date donor target corr err n'.split()).to_csv(P/f'{s.m}_{typ}_abbinamenti.csv',index=False)
 return arr[None,:,:],mode[None,:]
def ridge(s):
 # La normalizzazione trasversale include esclusivamente ETF nuovi con abbastanza dati recenti.
 x=np.log(s.L);hist=[];pairs=[];times=[];beta=[];rows=[]
 hs=s.mo[:-1]+1+s.o
 for k,j in enumerate(hs):
  if k>=2:
   h=hs[k-2];assert h+26<=j
   ok,A,_=feature(x[h-127:h]);y=x[h+21]-x[h];a=ok&np.isfinite(y)
   if a.sum()>10:
    w=A[a]-A[a].mean(0);hist.append([w.T@w/a.sum(),w.T@rank(y[a])/a.sum(),h+21])
  if len(hist)<12:continue
  t=np.mean([v[0] for v in hist],0);u=np.mean([v[1] for v in hist],0)
  ok,A,_=feature(x[j-127:j]);beta0=np.array([np.linalg.solve(t+l*np.eye(9),u) for l in [.1,.01,1.]])
  score=A@beta0.T;pp=np.argsort(-np.where(ok[:,None],score,-np.inf),axis=0,kind='stable')[:2].T
  assert ok[pp].all() and hist[-1][2]<=j-5
  pairs.append(pp);times.append(j-s.o);beta.append(beta0)
  rows.append([s.D[j],s.D[hist[-1][2]],len(hist),ok.sum()])
 ix=np.array(times);pairs=np.array(pairs)
 assert len(pairs) and ix[0]<s.mo[27]
 pd.DataFrame(rows,columns='data scadenza n_mesi n_etf'.split()).to_csv(P/f'{s.m}_ridge.csv',index=False)
 np.savez_compressed(P/f'{s.m}_ridge.npz',I=ix,pair=pairs,betas=beta)
 return ix,pairs
def regmodels(s):
 # W10 sui soli nuovi ETF, conversione di indice in uscita prima di applicare i target giornalieri.
 fn=(R/'W10/selezione.py').read_text();fn=fn[fn.index('def locale'):fn.index('def storici')]
 fn=fn[:fn.index(' with np.load')]+""" ix,pairs=rfit
 offset=ss.o
 l=np.log(ss.L);o=np.log(ss.A)
 """+fn[fn.index('lr=np.diff'):]
 fn=fn.replace('vec=[ix,pair,','vec=[ix,pair+ss.N,')
 g=dict(globals(),rfit=ridge(s),ss=s)
 exec(fn,g)
 return {k:v for k,v,_,_ in g['locale'](s.m,model.market(s.m))}
def original(s,prefix='G'):
 ids,w,mode,br,cap,shock=[s.orig[prefix+'_'+t] for t in 'ids weights mode brake cap shock'.split()]
 ids=np.where(ids>=s.N,ids+s.M,ids)
 return ids,w,mode,br,cap,shock
def sim(s,g,i=None,j=None,lag=0,bp=15,audit=False):
 ids,w,mode,br,cap,shock=g
 if i is None:i=s.start
 if j is None:j=s.end
 dist=np.where(br[:,None],s.q['dist'],.055)
 v,o,_=conto.simula(s.m,ids,w,mode,dist,cap,i,j,shock=shock,lag=lag,bp=bp,intere=1,slip=10)
 err=0
 if audit:
  err,_=check(s.m,i,j,v,o,dist,1,lag,bp,10,0,s.m=='TR')
 return v,o,err
def choose(s,lib):
 keys=list(lib);assert len(keys)==13 and keys[0]=='R10_UNICA'
 i=s.mo[27];cuts=s.mo[47:81];z=[];D=[];tab=[];out={};picks={k:[] for k in ['graduale','libero']}
 for k,g in lib.items():
  v,o,_=sim(s,g,i,cuts[-1]);assert np.all(o['id']>=s.N)
  for end in cuts[[0,17]]:
   v2,o2,_=sim(s,g,i,end)
   np.testing.assert_array_equal(v2,v[:len(v2)]);np.testing.assert_array_equal(o2,o[o['day']<end])
  z.append(v[cuts-i]);D.append(np.maximum.accumulate(1-v/np.maximum.accumulate(v))[cuts-i])
  out[k]=v;out[k+'_ord']=o
 z=np.array(z);D=np.array(D)
 for l,cut in enumerate(cuts):
  assert cut<s.mo[l+48]-5
  for tag,k,cost,score in select(z[:,l],D[:,l],(s.d[cut]-s.d[i]).days/365.2425):
   if tag in picks:
    picks[tag].append(k)
    tab.append([tag,s.d[s.mo[l+48]],s.d[cut],keys[k],z[k,l],D[k,l],score])
 pd.DataFrame(tab,columns='metodo data ultima strategia capitale calo punteggio'.split()).to_csv(P/f'{s.m}_selezione.csv',index=False)
 np.savez_compressed(P/f'{s.m}_interni.npz',**out)
 ext=pd.read_csv(F/'scelte.csv').query("area==@s.m and selettore=='graduale'")
 assert all(ext.fino<ext.mese);picks['esterno']=[keys.index(v) for v in ext.strategia]
 return picks
def merged(s,lib,plan):
 idx=np.array(plan)[np.clip(s.mo[48:].searchsorted(np.arange(s.n),'right')-1,0,33)]
 return tuple(np.stack([v[j] for v in lib.values()])[idx,np.arange(s.n)] for j in range(6))
def local():
 for s in S.values():
  for typ in ['D','NO_CLUSTER']:plans[s.m,typ]=H(s,typ)
 model.choices=lambda m,typ:plans[m,typ]
 base=model.train(('NO_CLUSTER',0));np.save(P/'s11.npy',base)
 for s in S.values():
  lib=regmodels(s)
  for tag in ['UNICA','E0013','E0414','S11']:
   rec=Recipe(**rc[tag]);t=model.path(s.m,0,rec.typ)
   ids,w=apply(t,base,rec,output=True)
   lib['H_'+tag]=(ids,w,t.mode,np.full(s.n,rec.brake),s.q['g'] if rec.cap else t.z.nocap,np.full(s.n,rec.shock))
  picks=choose(s,lib)
  s.more={'Ridge':lib['R10_UNICA'],'Locale':merged(s,lib,picks['graduale']),'Libero':merged(s,lib,picks['libero']),'Esterno':merged(s,lib,picks['esterno'])}
  s.lib=lib;s.picks=picks
def transferred(s,cross=False):
 r=S['TR'] if cross else s
 ids,w,mode,br,cap,shock=original(r)
 if cross:
  ix=r.d.searchsorted(s.d,'left')-1
  assert (r.d[ix[s.start:]]<s.d[s.start:]).all()
  ids,w,mode,br,cap,shock=[v[ix].copy() for v in (ids,w,mode,br,cap,shock)]
 # Ogni coppia effettiva resta assegnata fino a variazione degli identificativi.
 variants=['Ponte','Semestre'] if cross else ['Nuovi','M6','Selettiva','Stretta']
 targets={tag:np.full((s.n,2),s.T,'i8') for tag in variants}
 rows=[];prev=None;mon=None;selected={}
 for k in range(s.start,s.end):
  h=s.o+k;ab=tuple(ids[k]);key=s.d[k].to_period('M')
  if prev!=ab:
   choices=near(s,h,ab,r if cross else None)
   for c,(a,(b,rho,err,n)) in enumerate(zip(ab,choices)):
    if a>=r.N:continue
    rows.append([s.d[k],s.D[h-1],r.q['tickers'][a],s.q['tickers'][b],rho,err,n,rho>=.75 and err<=.75,rho>=.90 and err<=.45])
   selected[variants[0]]=[x[0] for x in choices]
   if not cross:
    for label,cr,er in [('Selettiva',.75,.75),('Stretta',.9,.45)]:
     selected[label]=[b if rho>=cr and err<=er else a for a,(b,rho,err,n) in zip(ab,choices)]
   prev=ab
  if key!=mon:
   selected[variants[1]]=momentum(s,h);mon=key
  for v in variants:targets[v][k]=selected[v]
 pd.DataFrame(rows,columns='data ultima fonte nuovo corr errore n base stretta'.split()).to_csv(P/f'{s.m}_{variants[0]}.csv',index=False)
 out={}
 for v in variants:
  mw=np.where(targets[v]<s.T,w,0.)
  assert np.all((targets[v][s.start:s.end]<s.T)|(mw[s.start:s.end]==0))
  out[v]=targets[v],mw,mode,br,cap,shock
 return out
