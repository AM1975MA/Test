from core import *
rows=[]
for m in M:
    nav=rd(Z/('nav_'+m+'.csv')).set_index('date')
    tab=rd(Z/'comparison.csv').query("m==@m and sample=='observed'").set_index('rule')
    for rule in ['half','veto']:
        target=tab.loc[rule,'invested'];w=target/tab.loc['UNICA','invested'];assert 0<w<=1
        gross=(1+nav.UNICA.pct_change().fillna(0)*w).cumprod()
        gross.index=pd.to_datetime(gross.index)
        rows.append(dict(m=m,rule=rule,invested=target,scale=w,**stats(gross,'2024')))
write(pd.DataFrame(rows),'scaled')
