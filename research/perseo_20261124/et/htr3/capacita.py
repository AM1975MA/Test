from base import *
from fractions import Fraction
x=pd.read_csv(P/'ordini_coda.csv')
y=[];sec=[]
for label,tag in [('G7','TR_Z_c1_G7'),('P','TR_Z_c1_P_libero')]:
 z=x[x.serie==tag].head(5)
 assert len(z)==5 and z.data.iloc[-1]=='2026-11-06'
 q=int(z.prima.iloc[0]);v=z.volume.to_numpy();m=z.limite_storico.to_numpy()
 h=np.minimum(v,m)
 cap=lambda a:sum(int(f//10) for f in a)
 a,b,c=cap(h),cap(v),cap(m)
 assert q-a==z.resto.iloc[-1]>0
 # Ordinamento delle soglie esatte inclusi i salti simultanei.
 lim=[Fraction(str(t)) for t in h]
 th=sorted(Fraction(i,1)/t for i in range(1,q+1) for t in lim)[q-1]
 assert sum(int(th*t) for t in lim)>=q and sum(int(th*t-Fraction(1,10**9)) for t in lim)<q
 y.append(dict(caso=label,copertura_pct=a/q*100,solo_giorno_pct=min(1,b/q)*100,solo_mediana_pct=min(1,c/q)*100,minimo_ex_post_pct=float(th*100),giorni_mediana_vincolante=sum(v>m),giorni_volume_vincolante=sum(v<m)))
 sec.append(dict(caso=label,inizio=q,congiunta=a,solo_giorno=b,solo_mediana=c,mancano=q-a,soglia=str(th)))
write(pd.DataFrame(y),out/'capacita.csv');write(pd.DataFrame(sec),P/'volumi.csv')
e=pd.read_csv(P/'episodi.csv');a=e.query("serie=='TR_Z_c1_G7'");print(a.groupby('stato').size())
print(y,sec)
