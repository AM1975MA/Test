# Diagnosi successiva, senza cambiare previsioni.
import pandas as pd,numpy as np
from pathlib import Path
from scipy.special import logit
D=Path('et156')
a=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip').dropna(subset=['ret'])
decomp=[];same=[]
for m,g in a.groupby('m'):
 for s,h in [('all',g),('R10',g[g.R<=10]),('R20',g[g.R<=20])]:
    for era,v in [('warm',h[h.date<'2024']),('test',h[h.date>='2024']),('all',h)]:
        tmp=[]
        for d,t in v.groupby('date'):
            x=logit(t.AP.values);y=(t.ret.values<0).astype(float)
            tmp.append([x.mean(),y.mean(),((x-x.mean())*(y-y.mean())).mean(),(x*y).mean()])
            if s!='R10' or era!='test':continue
            i,j=np.triu_indices(len(t),1)
            dr=np.sign(t.ret.values[i]-t.ret.values[j])
            for k,score in [('P',-x),('ORIG',-t.ORIG.values),('LP',-t.LP.values)]:
                hit=.5+.5*dr*np.sign(score[i]-score[j])
                for name,mask in [('same',y[i]==y[j]),('opposite',y[i]!=y[j]),('bothUp',(y[i]+y[j])==0),('bothDown',(y[i]+y[j])==2)]:
                    z=hit[mask&(dr!=0)]
                    if len(z):same.append([m,d,k,name,len(z),z.mean()])
        x,y,w,p=np.array(tmp).T
        between=np.mean((x-x.mean())*(y-y.mean()))
        total=p.mean()-x.mean()*y.mean()
        assert np.isclose(total,w.mean()+between)
        decomp.append([m,s,era,len(x),w.mean(),between,total])
c=pd.DataFrame(decomp,columns='m scope era dates within between total'.split())
c.to_csv(D/'covariance.csv',index=False)
t=pd.DataFrame(same,columns='m date model group n correct'.split())
t.to_csv(D/'same.csv',index=False)
print(c.query("scope=='R10'").round(5).to_string(index=False))
print(t.groupby(['m','group','model']).correct.mean().unstack().round(4))
