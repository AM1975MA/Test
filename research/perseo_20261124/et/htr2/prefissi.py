from comune import *
# Test su richieste prima degli esiti di giornata, a piani e stati storici fissati.
e=area('TR',True);state(e,'FULL');a=[]
with np.load(H/'work/conto_TR/barre.npz') as z:
 o,l,h,c,v,d,sp,b=np.moveaxis(z['raw'],2,0)
 valid=(b==1)&(v>0)&(l>0)&(h>=l)&(c>0)&(o>0)&(o<=h+1e-6)&(o>=l-1e-6)
 vv=np.where(valid,v,0)
del o,l,h,c,v,d,sp,b,valid
for model in ['Z','I150']:
 for sc in scens:
  for case in ['G7','QDP']:
   y,r,t=run(e,model,sc,case)
   subset=np.unique(t[(t[:,2]!=3)&(t[:,5]>0)&(t[:,0]>85),0].astype(int))
   q=.25 if 'Q' in case else .50;fr=scens[sc][1];kind='Q' if 'Q' in case else 'med'
   requests=0
   dates=subset[np.linspace(0,len(subset)-1,12).astype(int)]
   for k in dates:
    def before(x):
     return x[(x[:,0]==k)&(x[:,2]!=3)][:,[0,1,2,3,4,5,9]]
    orig=before(t);requests+=len(orig)
    cols=orig[:,1].astype(int)
    # Solo gli 80 volumi storici del titolo, nessuna lettura dal giorno k in poi.
    data=vv[k-80:k,cols]
    historic=np.array([np.quantile(data[i:i+20],q,axis=0) for i in range(61)])
    np.testing.assert_equal(historic[-1],e[kind][k,cols])
    if case=='QDP':
     real=np.where(e['ok'][k-60:k,cols]&(e['vol'][k-60:k,cols]>0),e['vol'][k-60:k,cols],0)
     capacity=np.floor(fr*np.minimum(historic[:-1],real))
     sums=np.stack([capacity[i:i+5].sum(0) for i in range(56)])
     np.testing.assert_array_equal(np.sort(sums,axis=0)[5],e['caps'][fr,kind][k,cols])
    arr=e['inputs'].copy()
    keep=[]
    for i,extreme in [(0,1.e9),(1,.0001),(7,0.)]:
     keep.append((i,arr[i][k].copy()));arr[i][k]=extreme
    prev=e['n'];e['n']=k+2
    try:alt,_,x=run(e,model,sc,case,arr=arr)
    finally:
     e['n']=prev
     for i,value in keep:arr[i][k]=value
    np.testing.assert_array_equal(before(x),orig)
    np.testing.assert_array_equal(y[:k],alt[:k])
   a.append(dict(modello=model,scenario=sc,prova=case,tagli=len(dates),intenzioni=requests,differenze=0))
pd.DataFrame(a).to_csv(out/'prefissi.csv',index=False)
print(pd.DataFrame(a).sum(numeric_only=True))
