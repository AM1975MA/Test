"""Verifica W27B. Nessuna selezione sui risultati esterni."""
from risultati import *
a=scala(read('stime_B'))
old=read('stime')
for c in ['id','orizzonte','n','freq','maturazione','l0']:
 np.testing.assert_equal(a[c].values,old[c].values)
np.testing.assert_equal(a.l1.values,old.l2.values)
for c,b in [('p0','p0'),('p1','p2')]:
 np.testing.assert_allclose(a[c],old[b],atol=1.e-12,rtol=0)
print('Scarto massimo B e BF',max(abs(a.p0-old.p0).max(),abs(a.p1-old.p2).max()))
a['r']=np.where(a.orizzonte=='mese',a.y,a.y5)
a=a[a.r.notna()].copy();y=(a.r>0).astype(float)
tags=['B','BF','L','LF','LP','LR']
for i,k in enumerate(tags):a[k]=(a['p'+str(i)]-y)**2
a['livello']=a.B-a.L
a['scarti']=a.L-a.LF
a['altri']=a.L-a.LP
a['percentili']=a.L-a.LR
contr=['livello','scarti','altri','percentili']
w=aggregate(a,tags+contr)
save(w,'mesi_B')
rows=[]
for key,q in w.groupby(B):
 for label,h in periods(q):rows.append([*key,label,len(h),*h[tags+contr].mean()])
u=pd.DataFrame(rows,columns=B+['periodo','mesi']+tags+contr)
save(u,'sintesi_B')
print(u[u.periodo.isin(['totale','pre26'])].round(6).to_string(index=False))
bands(w,contr,'_B')
