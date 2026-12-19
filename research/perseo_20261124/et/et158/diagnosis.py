import numpy as np,pandas as pd
from pathlib import Path
D=Path('et158')
rows=[]
for m in ['USA','EU','TR']:
    z=dict(np.load(D/(m+'.npz')))
    e=(abs(z['g'])>=.04)&np.isfinite(z['g'])
    for k,q in zip(z['models'],z['p'][e].T):
        y=z['g'][e]>0
        pred=q>.5
        rows.append([m,k,len(q),q.std(),*(np.quantile(q,[.05,.95])),pred.sum(),sum(pred&y),sum(pred&~y),sum(~pred&y),sum(~pred&~y)])
pd.DataFrame(rows,columns='m model n sd p05 p95 calls TP FP FN TN'.split()).to_csv(D/'diagnosis.csv',index=False,float_format='%.8f')
