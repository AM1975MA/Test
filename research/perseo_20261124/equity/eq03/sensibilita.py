import pandas as pd
from pathlib import Path
out=Path('eq03')
m=pd.read_csv(out/'mesi.csv')
rows=[]
for k in [2,10]:
    a=m[m.k==k].pivot(index="date",columns='model',values='r21')
    for period,b in [('tutto',a),('2026',a[a.index.str.startswith("2026")])]:
        for tag in ['B','C','TCM']:
            x=b[tag]
            best=x.idxmax()
            z=b.drop(index=best)
            delta=x-b.B
            loo=(delta.sum()-delta)/(len(b)-1)
            rows.append(dict(model=tag,k=k,period=period,n=len(b),mean=x.mean(),median=x.median(),
                best=best,best_return=x.max(),without_best=z[tag].mean(),base_without_best=z.B.mean(),
                delta=delta.mean(),min_delta_loo=loo.min(),max_delta_loo=loo.max()))
pd.DataFrame(rows).to_csv(out/'sensibilita.csv',index=False,float_format='%.10g')
