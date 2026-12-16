"""Descriptive decomposition after AD05C. No threshold estimated or changed."""
from forecast import *
q=readall('forecasts').merge(readall('outcomes'),on=ID,validate='1:1')
q=q[(q.balance<0)&(q.span>0)]
a=q[q.Percorso_persist>q.Percorso_recover].copy()
a['positive']=(a.finish>0).astype(int)
a['useful']=(a.cut>0).astype(int)
assert len(a)==204
save(a.groupby(['market','month']).agg(n=('month','size'),profit=('positive','sum'),
    earned=('useful','sum'),returned=('recover','sum'),balance=('balance','mean'),
    net=('finish','mean'),benefit=('cut','mean')).reset_index(),'risk_plans')
