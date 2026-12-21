from base import *
def run():
 score=[];win=[];det=[];match=[]
 origin=pd.read_csv(D/'controllo.csv')
 for m in areas:
  z,v,ix,d=load(m)
  for n in [34,58]:
   t=ix[-n-1:];dt=int((np.datetime64(d[-1])-np.datetime64(d[t[0]])).astype(int))
   for s in range(4):
    if n==58 and s not in (0,3):continue
    a=v[:,:,s];l=np.diff(np.log(a[...,t]),axis=-1);r=np.expm1(l)
    g=np.expm1(l.sum(-1)*365.2425/dt)
    risk=dd(a[...,t[0]:])
    sh=r.mean(-1)*np.sqrt(12)/r.std(-1,ddof=1);so=r.mean(-1)*np.sqrt(12)/np.sqrt((np.minimum(0,r)**2).mean(-1))
    for group,q in gr.items():
     keys=[m,group,n,scs[s]]
     ref=origin.query("area==@m and gruppo==@group and mesi==@n").set_index('nome')
     for i,b in enumerate(names):
      old=ref.loc[b]
      vals=[med(x[q,i]) for x in [g,risk,sh,so,r.min(-1),np.sort(r,axis=-1)[...,:2].mean(-1)]]
      assert abs(vals[0]-old[['cagr','cost','lag','joint'][s]])<2e-12
      if s==0:np.testing.assert_allclose(vals[1:4],old[['DD','Sh','So']].values.astype(float),atol=2e-12,rtol=0)
      score.append([*keys,b,*vals])
     for i,j in pairs:
      diff=g[q,i]-g[q,j]
      match.append([*keys,names[i],names[j],med(g[q,i])-med(g[q,j]),med(diff),med(risk[q,i]-risk[q,j]),(diff>eps).sum(),(np.abs(diff)<=eps).sum(),((diff>eps)&(sh[q,i]>sh[q,j]+eps)&(so[q,i]>so[q,j]+eps)).sum()])
    if s not in (0,3):continue
    for k in [6,12,24]:
     b=sums(l,k);w=np.stack([dd(a[...,t[x]:t[x+k]+1]) for x in range(n-k+1)],axis=-1)
     for group,q in gr.items():
      for i,j in pairs:
       x=b[q,i]-b[q,j];u=med(x);vdd=med(w[q,i])
       pos=int((u>eps).sum());neg=int((u<-eps).sum());ii=u.argmin()
       keys=[m,group,n,scs[s],k,names[i],names[j]]
       win.append([*keys,len(u),pos,len(u)-neg-pos,neg,np.expm1(np.median(u)),np.expm1(u[ii]),d[t[ii]],d[t[ii+k]],vdd.max(),med((x>eps).sum(-1)),(x.min(-1)>eps).sum(),(x.min(-1)>=-eps).sum()])
       if n==34 and k==12 and m=='TR' and s==0:
        for idx,y in enumerate(u):det.append([group,names[i],names[j],d[t[idx]],d[t[idx+k]],np.expm1(y),vdd[idx],int((x[:,idx]>eps).sum())])
 save('esiti','area gruppo mesi scenario nome cagr DD Sh So peggiore duePeggiori',score)
 save('diretto','area gruppo mesi scenario nome ref scarto appaiato dDD vince pari vinceTre',match)
 save('finestre','area gruppo mesi scenario k nome ref n vince pari perde mediana minimo dal al massimoDD vittorieMediane sempre maiSotto',win)
 save('annuali_TR','gruppo nome ref dal al relativo DD vinceConti',det)
if __name__=='__main__':run()
