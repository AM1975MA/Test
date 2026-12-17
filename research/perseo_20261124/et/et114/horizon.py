"""Descriptive cross-check added after scoring. Compare across identical monthly windows."""
from lock import *
a=get('decisions')
h=read(99,'scored_held.csv').rename(columns={'ticker':'buy','ret':'monthly_buy','end':'monthly_end'})
z=a[a.eligible_month & a.ok & (a.up==1)].merge(h[K+['buy','monthly_end','monthly_buy']],on=K+['buy','monthly_end'],validate='1:1')
assert len(z)==44 and z.monthly_buy.notna().all()
z['monthly_sell']=z.gap+read(99,'scored_held.csv').rename(columns={'ticker':'sell'}).merge(z[K+['sell']],on=K+['sell'],how='right',validate='1:1')['median']
z['earlier']=z.end<z.monthly_end
z['beats_monthly']=z.monthly_sell>z.monthly_buy
z['beats_native']=z.ret_sell>z.ret_buy
z['reinforce_loses']=z.net<0
assert np.allclose(z.loc[~z.earlier,'ret_sell'],z.loc[~z.earlier,'monthly_sell'])
print(z.groupby('market')[['earlier','beats_monthly','beats_native','reinforce_loses']].sum())
put(z[K+['sell','buy','monthly_end','end','earlier','beats_monthly','beats_native','reinforce_loses']],'horizon')
