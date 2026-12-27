"""W18B. Unico input finanziario delle decisioni = prezzi nuovi, per gruppo."""
import os,sys,ctypes as ct
for name in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[name]='1'
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np,pandas as pd,warnings
sys.path.insert(0,'W10')
import conto,pesi
from ranking import feature,rank
warnings.filterwarnings('ignore',category=RuntimeWarning)
B=Path('W18');P=B/'privato/solo';P.mkdir(exist_ok=True)
model=NS(ctrail=ct.CDLL(str(Path('D2/tmp/trail.so').resolve())).targets,digit=lambda s:np.array(list(map(int,s)),np.int32))
model.ctrail.argtypes=[ct.c_int]*5+[ct.c_void_p]*10+[ct.c_int]*4+[ct.c_void_p]*2
model.ctrail.restype=None
for file,start,end in [('W10/conto_test.py','def check','def verifica'),('W11/prova.py','def draw','def area'),('W18/motore.py','def momentum','def H('),('W18/motore.py','def ridge(','def regmodels'),('W18/motore.py','def merged','def local')]:
 src=Path(file).read_text();exec(src[src.index(start):src.index(end,src.index(start))])
def grid(m):
 area='TR' if m=='IND' else m
 with np.load(P.parent/f'{area}_mercato.npz') as z:D=pd.DatetimeIndex(z['dates']);x=z['daily'];names=z['names']
 if m=='IND':
  f=pd.read_csv(P.parent/'famiglie_TR.csv').set_index('ticker').loc[names]
  keep=(~f.giavisto & (f.id!=f.famiglia)).values
  names=names[keep];x=x[:,keep];assert len(names)==112
 n=len(names);L=x[:,:,1];A=x[:,:,0];V=x[:,:,3]
 d=D[D>='2020-01-01'];o=D.get_loc(d[0]);mo=np.flatnonzero(~d.to_period('M').duplicated())
 assert len(mo)==83 and mo[-1]==len(d)-1 and d[-1]==pd.Timestamp('2026-11-02')
 def prev(a):return pd.DataFrame(a).ffill().shift().to_numpy()[o:]
 def pad(a,v=1):return np.ascontiguousarray(np.column_stack([a,np.full((len(d),2),v,dtype=a.dtype)]))
 def filled(a):return pd.DataFrame(a).ffill().fillna(1).to_numpy()
 cl=L[o:];pr=prev(L);un=np.ones(len(d))
 sigma=np.log(pd.DataFrame(cl)).diff().rolling(21,min_periods=18).std().shift()
 c=pd.DataFrame(cl);recover=((c>c.shift(5)).shift(1,fill_value=False)&(c.shift()>c.shift(2).rolling(10).max())).to_numpy()
 q=dict(C=pad(filled(cl)),O=pad(np.where(np.isfinite(A[o:]),A[o:],np.nan_to_num(pr,nan=1.))),low_observed=pad(np.isfinite(cl)),width=pad(np.clip(2*np.sqrt(5)*sigma.to_numpy(),.08,.18)),recover=pad(recover,False),g=un,cooldown_rule=np.zeros(len(d),'u1'),recovery=np.zeros(len(d),bool))
 op,close,lo=(x[:,:,i] for i in ([4,5,6] if area=='TR' else [0,1,2]))
 pc=prev(close);ok=(op[o:]>0)&(pc>0)
 mark=filled(np.where(ok,op[o:],np.nan)) if area=='TR' else q['O'][:,:n]
 div=x[o:,:,7] if area=='TR' else None
 two=cl[2:]/cl[:-2];better=(cl[2:]>cl[1:-1])&(two>np.nanmean(two,axis=1)[:,None])
 conf=np.where(better,close[o+2:],np.nan)
 med=pd.DataFrame(V).fillna(0.).rolling(20).median().shift().to_numpy()[o:]
 g=(mark,lo[o:],pc,ok,conf,med,div)
 conto.carica=lambda k:q
 conto.griglia=lambda k,nominale:g
 return NS(m=m,area=area,q=q,D=D,d=d,n=len(d),o=o,mo=mo,start=mo[48],end=mo[82],new=names,N=0,T=n,V=V,L=L,A=A,lr=np.diff(np.log(L),axis=0,prepend=np.nan),nom=(area=='TR'))
def build(s):
 f=Path('W10/selezione.py').read_text();f=f[f.index('def locale'):f.index('def storici')]
 f=f[:f.index(' with np.load')]+""" ix,pairs=rfit
 offset=ss.o
 l=np.log(ss.L);o=np.log(ss.A)
 """+f[f.index('lr=np.diff'):]
 ix,pp=ridge(s);z=NS(q=s.q,n=s.n,cash=s.T,start=s.mo[24])
 lib={}
 for typ in ['R','M']:
  pairs=pp if typ=='R' else np.repeat(np.array([momentum(s,k+s.o) for k in ix])[:,None,:],3,1)
  g=dict(globals(),rfit=(ix,pairs),ss=s);exec(f,g)
  for key,vals,_,_ in g['locale'](s.m,z):
   ids,w,mode,br,cap,shock=vals
   lib[key if typ=='R' else 'Semestre']=(ids,w,mode,np.zeros(s.n,bool),np.ones(s.n),np.zeros(s.n,bool))
   if typ=='M':break
 return lib
def run(s,g,a,b,lag=0,bp=15):
 ids,w,mode,_,cap,_=g
 assert np.max(w.sum(1))<=1+1e-10
 nav,orders,_=conto.simula(s.area,ids,w,mode,.055,cap,a,b,lag=lag,bp=bp,slip=10,intere=1,shock=False)
 assert (orders['id']<len(s.new)).all()
 return nav,orders
tot=[];audit=[];logs=[];month=[];exposure=[];comp=[];boots=[]
idx=((np.random.default_rng(16027).integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(10000,-1)[:,:34]
for m in ['TR','IND','USA','EU']:
 s=grid(m);lib=build(s);keys=list(lib)[:9];assert len(lib)==10
 a=s.mo[27];cuts=s.mo[47:81];E={};z=[];D=[]
 for key in keys:
  v,r=run(s,lib[key],a,cuts[-1]);E[key]=v;E[key+'_ord']=r
  for cut in cuts[[0,17]]:
   v1,r1=run(s,lib[key],a,cut);np.testing.assert_equal(v1,v[:len(v1)]);np.testing.assert_equal(r1,r[r['day']<cut])
  z.append(v[cuts-a]);D.append(np.maximum.accumulate(1-v/np.maximum.accumulate(v))[cuts-a])
 picks={'graduale':[],'libero':[]}
 for k,cut in enumerate(cuts):
  assert cut<s.mo[48+k]-5
  for method,j,cost,score in select(np.array(z)[:,k],np.array(D)[:,k],(s.d[cut]-s.d[a]).days/365.2425):
   if method not in picks:continue
   picks[method].append(j);logs.append([m,method,s.d[s.mo[48+k]],s.d[cut],keys[j],score,z[j][k],D[j][k]])
 E['names']=s.new;np.savez_compressed(P/f'{m}_interni.npz',**E)
 eq={label:merged(s,{k:lib[k] for k in keys},picks[label]) for label in picks}
 eq.update(Ridge=lib['R10_UNICA'],Semestre=lib['Semestre'])
 yy=(s.d[s.end]-s.d[s.start]).days/365.2425
 returns={};out={}
 for tag,g in eq.items():
  out[tag+'_ids']=g[0];out[tag+'_w']=g[1]
  for scenario,lag,bp in [('base',0,15),('ritardo1',1,15),('costi30',0,30)]:
   v,o=run(s,g,s.start,s.end,lag,bp);key=tag+'_'+scenario;out[key]=v;out[key+'_ord']=o
   err,cash=check(s.area,s.start,s.end,v,o,np.full((s.n,s.T),.055),1,lag,bp,10,0,s.nom)
   day=o['day'];ids=o['id'];vol=s.V[day.astype(int)+s.o,ids]
   if scenario=='base':
    for cut in s.mo[49:82]:
     v1,o1=run(s,g,s.start,cut);np.testing.assert_equal(v1,v[:len(v1)]);np.testing.assert_equal(o1,o[o['day']<cut])
    r=np.diff(np.log(v[s.mo[48:]-s.start]));returns[tag]=r
    for dt,ln in zip(s.d[s.mo[48:82]],r):month.append([m,tag,dt.strftime('%Y-%m'),ln])
    for name in s.new[np.unique(ids)]:exposure.append([m,tag,name])
   rr=np.diff(v)/v[:-1];dd=(v/np.maximum.accumulate(v)-1).min();y=v[s.mo[[48,60,72,82]]-s.start]
   tot.append([m,tag,scenario,s.T,len(set(ids)),100*((v[-1]/1e4)**(1/yy)-1),v[-1],100*dd,np.sqrt(252)*rr.mean()/rr.std(ddof=1),*list(100*(y[1:]/y[:-1]-1)),len(o),int((abs(o['qty'])>vol).sum())])
   audit.append([m,tag,scenario,err,cash,33 if scenario=='base' else 0])
 np.savez_compressed(P/(m+'.npz'),**out,dates=s.d[s.start:],names=s.new)
 for u,w in [('graduale','Semestre'),('graduale','Ridge'),('libero','graduale')]:
  x=returns[u];y=returns[w];b=100*(np.exp(x[idx].sum(1)/yy)-np.exp(y[idx].sum(1)/yy))
  boots.append(b);comp.append([m,u,w,100*(np.exp(x.sum()/yy)-np.exp(y.sum()/yy)),*np.percentile(b,[2.5,97.5]),(x>y+1e-12).sum(),(np.convolve(x-y,np.ones(12),'valid')>1e-12).sum()])
 print(m,'ok',flush=True)
def save(file,rows,keys,where=B):
 tab=pd.DataFrame(rows,columns=keys.split());tab.to_csv(where/('solo_'+file+'.csv'),index=False,float_format='%.12g');return tab
tab=save('conti',tot,'area regola scenario n comprati CAGR capitale maxDD Sharpe R2024 R2025 R2026 ordini oltre_volume')
print(tab[tab.scenario=='base'].round(2).to_string(index=False))
save('controlli',audit,'area regola scenario scarto cassaMin prefissi')
save('selettore',logs,'area regola data ultimo modello score capitale calo',P)
save('mesi',month,'area regola mese logret')
save('titoli',exposure,'area regola ticker',P)
delta=np.array([r[3] for r in comp]);b=np.stack(boots,axis=1);sd=b.std(0,ddof=1);ok=sd>1e-10
mult=np.percentile(np.max(abs((b[:,ok]-delta[ok])/sd[ok]),axis=1),95)
save('confronti',[row+[v-mult*d,v+mult*d] for row,v,d in zip(comp,delta,sd)],'area A B delta p025 p975 vinti finestre12 inf_sim sup_sim')
