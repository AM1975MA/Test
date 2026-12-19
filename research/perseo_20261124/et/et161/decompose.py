from pathlib import Path
import numpy as np,pandas as pd
D=Path('et161')
rows=[]
for m in ['USA','EU','TR']:
 z=dict(np.load(D/(m+'.npz')))
 u=(z['day'][z['i']]<'2026-10')&np.isfinite(z['R'][:,19])
 g=z['i'][u];_,g=np.unique(g,return_inverse=True)
 def avg(x):return np.bincount(g,weights=x)/np.bincount(g)
 for j,h in enumerate(z['H']):
    p=z['p'][u,j].astype(float);y=z['y'][u,j if h else 3].astype(float)
    a=avg(p);b=avg(y);den=p.std()*y.std()
    between=np.mean((a[g]-p.mean())*(b[g]-y.mean()))/den
    within=np.mean((p-a[g])*(y-b[g]))/den
    total=np.corrcoef(p,y)[0,1]
    assert np.isclose(total,within+between)
    rows.append([m,h,total,between,within,np.corrcoef(a,b)[0,1],np.corrcoef(p-a[g],y-b[g])[0,1]])
pd.DataFrame(rows,columns='m model pooled between_contribution within_contribution mean_corr centered_corr'.split()).to_csv(D/'decomposition.csv',index=False,float_format='%.10g')
