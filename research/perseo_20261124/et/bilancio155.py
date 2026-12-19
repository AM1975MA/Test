import sys
sys.path.insert(0,'et153')
from core import *
for m in M:
 with e.data(m) as h:
    v=e.c.run_native(h.pk,h.tape,'base')['nav'].loc['2022':]
    a=rd('et127/out/all.csv').query("key=='UNICA_on_base' and market==@m").iloc[0]
    assert np.isclose(v.iloc[0],a.initial) and np.isclose(v.iloc[-1],a.final)
    assert np.allclose(v.loc['2024':],rd('et155/nav_'+m+'.csv').UNICA)
    y=v.groupby(v.index.year).first()
    z=v.groupby(v.index.to_period('M')).first()
    l=np.log(z).diff().dropna()
    print(m,v.index[0],v.index[-1],stats(v,'2022'), stats(v.loc[:'2024-01-02'],'2022')['cagr'],100*(pd.concat([y,v.iloc[[-1]]]).pct_change().values[1:]),len(l),l.nlargest(3).sum()/l.sum(),l.nlargest(3).index)
