"""Private subset necessary for the fully offline KR10 check."""
import pandas as pd
from inputs import x6,areas
rows=[]
k=pd.read_parquet('private/index.parquet')
for m in areas:
    for h in (5,21):
        u=x6(m,h,['data','j','verso','valido'])
        v=k.loc[k.area==m,['data','j']].merge(u,how='left',on=['data','j'],validate='one_to_one')
        v['area']=m;v['H']=h;rows.append(v)
pd.concat(rows,ignore_index=True).to_parquet('private/x6_verso.parquet',index=False)
