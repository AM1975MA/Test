from conti import *
# Ricalcolo su dati fisicamente troncati. Ogni data interna di ciascun piano esterno, ogni conto candidato.
inn=pd.read_csv(P/'interni.csv.gz');dec=pd.read_csv(P/'decisioni.csv.gz')
def check(b):
 bid=bids[b];fac,_=make(b)
 a=inn[inn.id==bid].to_numpy().reshape(55,len(fix),5)
 saved=dec[dec.id==bid].iloc[:,5:9].to_numpy()
 checks=[]
 for j in range(j0,len(I)):
  e=I[j-1];ii=I[:j-1];pp=pairs[:j-1,b]
  assert ii[-1]<e and e<=I[j]-5
  info=np.c_[W[:j-1,b],np.zeros(j-1)]
  raw=targets(ii,pp,e+1,info=info)
  bal=[];draw=[]
  for f in fac:
   y,_,_,_=run(ii,pp,end=e,scale=f[:e+1],raw=raw)
   bal.append(y[-1]);draw.append(100*np.max(1-y/np.maximum.accumulate(y)))
  ab=np.max(abs(a[j-j0,:,3]-bal));ad=np.max(abs(a[j-j0,:,4]-draw));assert ab<1e-5 and ad<1e-7
  rule=[]
  for g in groups:
   ok=[i for i in g if bal[i]>bal[0]+1e-7 and draw[i]<=draw[0]+1e-10]
   rule.append(fix[max(ok,key=bal.__getitem__)] if ok else 'R')
  assert np.array_equal(rule,saved[j-j0])
  checks.append([bid,j,e,ab,ad])
 return checks
if __name__=='__main__':
 with get_context('fork').Pool(2) as pool:
  checks=[]
  for i,t in enumerate(pool.imap(check,range(len(bids)))):
   checks+=t
   if i%15==0:print(m,i,len(checks),flush=True)
 pd.DataFrame(checks,columns='id j fine errore_saldo errore_dd'.split()).to_csv(P/'audit_interno.csv.gz',index=False)
 print(m,'ok',len(checks)*len(fix))