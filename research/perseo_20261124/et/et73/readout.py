"""Additional descriptive counts on frozen estimates. No new account or threshold."""
from base import *
a=get('detail')
rows=[]
for m in M:
    h=a.query('market==@m')
    flips=h.direct*h.gain<0
    assert (h.total.abs()>1.e-9).all()
    for rule,col in [('NETTO','direct'),('DUE','gain')]:
        good=h[col]*h.total>0
        pos=h[col]>0
        both=pos & (h.p>.5)
        for name,subset in [('positive',pos),('both',both),('confirmed',h[rule])]:
            u=h[subset]
            rows.append(dict(market=m,rule=rule,step=name,n=len(h),correct_margin=good.sum(),flips=flips.sum(),
              correct_flips=(good&flips).sum(),correct_probability=((h.p-.5)*h.total>0).sum(),
              selected=len(u),positive=(u.total>0).sum(),mean_points=u.total.mean()))
save(rows,'decision_steps')
