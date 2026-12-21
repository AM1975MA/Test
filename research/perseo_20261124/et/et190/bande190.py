"""Estratto delle bande originarie senza ridurre la famiglia statistica dopo aver selezionato i candidati."""
from confronti import *
df=pd.read_csv(H.parent/'et188/out/bande.csv.gz')
assert len(df)==3948 and (df.famiglia==1316).all() and (df.lo95<=0).all() and (df.hi95>=0).all()
x,r,L=load()
keys=[(l+':base' if i!=5 else 'UNICA:O_7')+'/UNICA:base' for i,l in enumerate(L) if i]
s=df[(df.area=='TR')&df.contrasto.isin(keys)]
assert len(s)==21
for i,k in enumerate(keys,1):
 np.testing.assert_allclose(s[s.contrasto==k].delta,np.median(x[2,:90,i,0,9])-np.median(x[2,:90,0,0,9]),atol=1.e-11,rtol=0)
save(s,O/'bande_TR.csv')
