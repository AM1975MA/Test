"""Riscontro dei conti, permutazioni e controllo descrittivo sulla scelta dei tre panieri TR."""
from confronti import *
def prove():
 z=pd.read_csv(P/'esiti_terne.csv');perm=pd.read_csv(O/'permutazioni.csv')
 out=[];mean=[]
 for (h,label),q in z.groupby(['mesi','strategia'],sort=False):
  assert len(q)==90
  for cat,s in [('vittorie','v'),('filtri','p')]:
   a=q[[s+m for m in M]].to_numpy(bool).reshape(3,30,3)
   mask=a[:,:,2];sums=mask.sum(1)
   ok=(mask[0,:,None,None]&mask[1,None,:,None]&mask[2,None,None,:]).sum()
   assert ok==sums.prod()
   exact=(a.sum(1).prod(axis=1)/900.).sum()
   out.append([h,label,cat,*sums,int(mask[:,0].sum()),ok,27000,ok/27000])
   if label!='UNICA':
    row=perm[(perm.mesi==h)&(perm.strategia==label)&(perm.metrica==cat)].iloc[0]
    assert abs(exact-row.media)<.16 and row.osservato==a.all(2).sum()
    mean.append([h,label,cat,row.osservato,exact,row.media])
 save(pd.DataFrame(out,columns='mesi strategia metrica n40 n60 n80 esempiOK terneOK combinazioni quota'.split()),O/'terne_solo_TR.csv')
 save(pd.DataFrame(mean,columns='mesi strategia metrica osservato mediaEsatta mediaSimulata'.split()),O/'attese_terne.csv')
def check():
 x,r,L=load();c=pd.read_csv(O/'conti.csv')
 assert len(c)==288 and len(c.drop_duplicates(['mesi','area','gruppo','strategia']))==288
 for i,m in enumerate(M):
  a=np.load(P/f'conti_{m}.npz');nav=a['nav'];ix=a['mesi'];dates=a['giorni'].astype('datetime64[D]');orders=a['fills'];sizes=a['sizes']
  assert len(orders)==sizes.sum() and len(sizes)==2912
  assert abs(a['check'][:,1]).max()<1.e-6
  np.testing.assert_allclose(np.diff(np.log(nav[...,ix]),axis=-1),x[i,...,17:75],rtol=0,atol=1.e-12)
  count=np.add.reduceat((orders['day']>=ix[24]).astype(int),np.r_[0,sizes.cumsum()[:-1]])
  assert np.array_equal(count,x[i,...,11].ravel())
  for h,col in [(34,9),(58,0)]:
   t=ix[-h-1];dt=(dates[-1]-dates[t]).astype(int)
   v=nav[...,t:];cg=(v[...,-1]/v[...,0])**(365.2425/dt)-1
   dd=(1-v/np.maximum.accumulate(v,axis=-1)).max(-1)
   for yy,k in [(cg,col),(dd,col+1)]:np.testing.assert_allclose(yy,x[i,...,k],atol=2.e-12,rtol=0)
   for j,label in enumerate(L):
    d=cg[:,j]-cg[:,0];gap=np.log(nav[:,j,0,ix[-h-1:]]/nav[:,0,0,ix[-h-1:]])
    dz=np.diff(gap,axis=1);res=np.minimum(dz,0).sum(1)+np.sort(np.maximum(dz,0),axis=1)[:,:-3].sum(1)
    ok=(d[:,0]>=.01-EPS)&(d[:,1:]>=-EPS).all(1)&((dd[:,j]-dd[:,0])<=.01+EPS).all(1)&(res>EPS)&(cg[:,j,0]>=cg[:,1,0]-EPS)
    rows=c[(c.mesi==h)&(c.area==m)&(c.strategia==label)]
    for u in rows.itertuples():
     sl={'90':slice(90),'40%':slice(30),'60%':slice(30,60),'80%':slice(60,90),'catalogo':90,'TR71':0,'TR171':30,'TR271':60}[u.gruppo]
     assert int(ok[sl].sum())==u.passa and abs(np.median(cg[sl,j,0])-u.CAGR)<1.e-11
  print(m,len(sizes),len(orders),'OK')
if __name__=='__main__':
 import sys
 check()
 if '--check' not in sys.argv:prove()
