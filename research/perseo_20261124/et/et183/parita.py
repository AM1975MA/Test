from base183 import *
def verify(split):
 rows=IDX[split];st={'scelta':'train','verifica':'valid','tutti':'all'}[split]
 prev=pd.read_csv(root/'et182/out/misti_comuni.csv')
 tab=[]
 for n,q in [('UNICA','UNICA'),('A00','EXTRA'),('B10','MAIN'),('S10','POST'),('D00','MAX900')]:
  p=load(n,rows,fx=False)
  for tag,k in [('USA',[1.,0,0]),('EU',[0.,1,0]),('TR',[0.,0,1]),('MIX',THIRDS),('USA+TR',HALF),('USA+EU',[.5,.5,0.]),('EU+TR',[0.,.5,.5])]:
   c,d=path(p,k,fee=0.)
   a=prev[(prev.split==st)&(prev.name==q)&(prev['mix']==tag)].iloc[0]
   assert len(c)==a.n
   e=max(abs(np.median(c)-a.med),abs(np.quantile(c,.1)-a.p10),abs(np.quantile(d,.9)-a.dd90))
   assert e<1.e-10
   tab.append([n,tag,len(c),np.median(c),np.quantile(d,.9),e])
 save(pd.DataFrame(tab,columns='regola mix n med dd90 err'.split()),f'raccordo_{split}.csv')
 print(split,len(tab),max(t[-1] for t in tab))
if __name__=='__main__':verify(sys.argv[1])
