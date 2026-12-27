from motore import *
audit=[];stats=[];ret=[];detail=[];risks=[]
def analyze(s,tag,g):
 ids,w,mode,br,cap,shock=g
 if tag in ['Nuovi','M6','Ridge','Locale','Esterno','Libero','Ponte','Semestre','M6locale']:
  assert (ids[s.start:s.end]>=s.N).all()
 np.savez_compressed(P/(s.m+'_'+tag+'_target.npz'),ids=ids,w=w,mode=mode,brake=br,cap=cap,shock=shock)
 out={}
 for name,lag,bp in [('base',0,15),('ritardo1',1,15),('costi30',0,30)]:
  v,o,err=sim(s,g,lag=lag,bp=bp,audit=True);out[name]=v;out[name+'_ord']=o
  if tag in ['G','M'] and name=='base':
   np.testing.assert_array_equal(v,s.orig[tag]);np.testing.assert_array_equal(o,s.orig[tag+'_ord'])
  if name=='base':
   for cut in s.mo[49:82]:
    v1,o1,_=sim(s,g,j=cut)
    np.testing.assert_array_equal(v1,v[:len(v1)]);np.testing.assert_array_equal(o1,o[o['day']<cut])
  r=v[1:]/v[:-1]-1;mx=(v/np.maximum.accumulate(v)-1).min();yr=(s.d[s.end]-s.d[s.start]).days/365.2425
  cagr=100*((v[-1]/v[0])**(1/yr)-1);idx=s.mo[48:]-s.start
  log=np.diff(np.log(v[idx]))
  op,low,pc,obs,confirm,med,dv=G[s.m]
  u,inv=np.unique(o['id'],return_inverse=True)
  pos=np.zeros((len(v),len(u)));np.add.at(pos,(o['day'].astype(int)-s.start+1,inv),o['qty']);pos=pos.cumsum(0)
  exposure=pos[1:]*op[s.start+1:s.end+1,u]
  spent=exposure[:,u>=s.N].sum()
  buys=o[o['qty']>0];nr=len(set(buys['id'][buys['id']>=s.N]))
  stale=((pos[1:]>0)&~obs[s.start+1:s.end+1,u])
  actual=(np.sum(exposure[:,u>=s.N],axis=1)>0).sum()
  gaps=int((~np.isfinite(op[o['day'],o['id']])).sum());assert not gaps
  audit.append([s.m,tag,name,len(o),err,33 if name=='base' else 0,int(stale.sum()),np.sum((pos[-1]>0)&(~obs[s.end,u])),sum((o['qty']>med[o['day'],o['id']])&(o['qty']>0))])
  stats.append([s.m,tag,name,cagr,v[-1],100*mx,np.sqrt(252)*r.mean()/r.std(ddof=1),len(o),int(o['stop'].sum()),o['fee'].sum(),len(u),nr,100*spent/exposure.sum(),100*spent/v[1:].sum(),actual,*[100*(np.exp(z.sum())-1) for z in [log[:12],log[12:24],log[24:]]]])
  if name=='base':
   for dt,ln in zip(s.d[s.mo[48:82]],log):ret.append([s.m,tag,dt.strftime('%Y-%m'),ln])
   f=np.zeros_like(pos)
   np.add.at(f,(o['day'].astype(int)-s.start+1,inv),-o['qty']*o['price']-o['fee'])
   if dv is not None:f+=pos*dv[s.start:s.end+1,u]
   pnl=f.cumsum(0)+pos*op[s.start:s.end+1,u]
   np.testing.assert_allclose(pnl.sum(1),v-1e4,atol=1e-6,rtol=0)
   for h,i in enumerate(u):
    detail.append([s.m,tag,s.q['tickers'][i],i>=s.N,pnl[-1,h],exposure[:,h].sum()/exposure.sum()*100,int(stale[:,h].sum())])
   for t,y in enumerate(pos[1:]):
    for c in np.flatnonzero(y):
     j=u[c]
     gain=y[c]*(op[s.start+t+1,j]/op[s.start+t,j]-1)
     if j>=s.N and abs(gain/y[c])>.15:risks.append([s.m,tag,s.d[s.start+t+1],s.q['tickers'][j],gain/y[c],y[c]])
 np.savez_compressed(P/(s.m+'_'+tag+'_conto.npz'),**out)
def main():
 prepare()
 for s in S.values():
  for tag in ['G','M']:analyze(s,tag,original(s,tag))
  print(s.m,'G e M identici, 66 prefissi',flush=True)
  for tag,g in transferred(s).items():analyze(s,tag,g)
  if s.m=='USA':
   for tag,g in transferred(s,True).items():analyze(s,tag,g)
  print(s.m,'trasferimento',flush=True)
 local()
 # M6 con gestione locale. Le regressioni S11 sono quelle dell'esperimento locale, congelate.
 for s in S.values():
  h=H(s,'D',True);plans[s.m,'D']=plans[s.m,'NO_CLUSTER']=h
  ix,pairs=ridge(s);pp=np.array([momentum(s,k+s.o)-s.N for k in ix])
  fn=(R/'W10/selezione.py').read_text();fn=fn[fn.index('def locale'):fn.index('def storici')]
  fn=fn[:fn.index(' with np.load')]+""" ix,pairs=rfit
 offset=ss.o
 l=np.log(ss.L);o=np.log(ss.A)
 """+fn[fn.index('lr=np.diff'):]
  fn=fn.replace('vec=[ix,pair,','vec=[ix,pair+ss.N,')
  g=dict(globals(),rfit=(ix,np.repeat(pp[:,None,:],3,1)),ss=s);exec(fn,g)
  lib={k:v for k,v,_,_ in g['locale'](s.m,model.market(s.m))}
  base=np.load(P/'s11.npy');data=base[:,:12].copy();sel=data[:,11]==model.M.index(s.m)
  for tag in ['UNICA','E0013','E0414','S11']:
   rec=Recipe(**rc[tag]);t=model.path(s.m,0,rec.typ)
   if tag=='S11':
    x=model.features(t);y=base.copy()
    for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
     part=data.copy();test=(data[:,9]>=k)&(data[:,9]<k+3)
     part[sel&test,:6]=x[test[sel]];part[part[:,10]>=k,6:9]=np.nan;part[part[:,9]>=k+3,:9]=np.nan
     y[test,12:]=model.from_pairs(part)[test,12:]
   ids,w=apply(t,y if tag=='S11' else None,rec,output=True)
   lib['H_'+tag]=(ids,w,t.mode,np.full(s.n,rec.brake),s.q['g'] if rec.cap else t.z.nocap,np.full(s.n,rec.shock))
  s.more['M6locale']=merged(s,lib,s.picks['graduale'])
  for tag,g in s.more.items():analyze(s,tag,g)
  print(s.m,'locale verificato',flush=True)
 def dump(path,data,keys):pd.DataFrame(data,columns=keys.split()).to_csv(path,index=False,float_format='%.13g')
 dump(B/'conti.csv',stats,'area strategia scenario CAGR capitale maxDD Sharpe ordini stop costi titoli nuovi peso_nuovi_investito peso_nuovi_nav giorni_nuovi R2024 R2025 R2026')
 dump(B/'verifiche.csv',audit,'area strategia scenario movimenti errore_max prefissi barre_assenti_posizione assenze_finali acquisti_oltre_volume_mediano')
 dump(B/'mesi.csv',ret,'area strategia mese logret')
 dump(P/'contributi.csv',detail,'area strategia titolo nuovo pnl peso assenti')
 dump(P/'salti.csv',risks,'area strategia data titolo salto quantita')
if __name__=='__main__':main()
