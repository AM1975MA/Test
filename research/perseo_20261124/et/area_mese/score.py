import pandas as pd,numpy as np
from pathlib import Path
D=Path('area_mese')
t=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip')
rng=np.random.default_rng(159);ix=((rng.integers(33,size=(5000,11,1))+np.arange(3))%33).reshape(5000,33)
r=[];q=[];s=[]
def ba(x,y):
 return .5*((x[y>0]>0).mean()+(x[y<=0]<=0).mean())
for m,g in t.groupby('market'):
 h=g.dropna(subset=['A'])
 assert h[['S','F','A','last']].notna().all().all()
 print(m,h.F.min(),h.F.max())
 q.append(dict(m=m,n=len(g),valid=len(h),AF=h.A.corr(h.F),SF=h.S.corr(h.F),diffAF=((h.A>0)!=(h.F>0)).mean(),diffLast=((h.A>0)!=(h['last']>0)).mean(),diffSF=((h.S>0)!=(h.F>0)).mean(),posNeg=((h.A>0)&(h.F<0)).sum(),negPos=((h.A<0)&(h.F>0)).sum(),Apos=(h.A>0).mean(),BA_A=ba(h.pA,h.A),BA_F=ba(h.pF,h.A),BA_Aend=ba(h.pA,h.F),BA_Fend=ba(h.pF,h.F)))
 for d,b in g.groupby('date'):
    a=b.dropna(subset=['A'])
    row=dict(m=m,date=d,n=len(b),valid=len(a),Aall=a.A.mean(),Fall=a.F.mean())
    for k in ['A','F']:
        top=b.nlargest(int(np.ceil(len(b)/10)),'p'+k)
        row['size']=len(top);row['valid'+k]=top.A.count()
        for v in ['A','F']:
            row[v+k]=top[v].mean()
            row['corr'+v+k]=a['p'+k].corr(a[v])
    r.append(row)
 w=pd.DataFrame(r).query('m==@m')
 assert len(w)==33 and w.notna().all().all()
 print(w.mean(numeric_only=True).round(5).to_dict())
 for v in ['A','F','corrA','corrF']:
    z=(w[v+'A']-w[v+'F']).values
    lo,hi=np.quantile(z[ix].mean(1),[.025,.975])
    s.append(dict(m=m,metric=v,area=w[v+'A'].mean(),final=w[v+'F'].mean(),delta=z.mean(),lo=lo,hi=hi,wins=(z>0).sum()))
for k,x in [('summary',q),('months',r),('comparison',s)]:
 pd.DataFrame(x).to_csv(D/(k+'.csv'),index=False,float_format='%.9g')
