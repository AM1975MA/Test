from freeze import *
x=rd('et151/base.csv');rows=[]
p=rd(Z/'plans.csv').query("rule=='I2' and date<'2026-10'")
l=rd(Z/'legs.csv').query("rule=='I2' and scope=='plan'")
for m,z in p.groupby('market'):
    g=z.melt(id_vars=['market','date'],value_vars=['a','b'],value_name='ticker').merge(x,on=['market','date','ticker'],validate='1:1')
    assert len(g)==66 and g.gain.notna().all()
    g=g.merge(l[l.m==m][['date','ticker','weight']],on=['date','ticker'],how='left')
    g['weighted']=g.weight.fillna(0)*g.gain
    w=g.groupby('date').weighted.sum();equal=g.groupby('date').gain.mean()
    q=rd(Z/('nav_'+m+'.csv')).set_index('date').I2
    dates=sorted(z.date)+[g.end.max()]
    a,b=[((1+u).prod()**(12/33)-1)*100 for u in [equal,w]]
    assert abs(a-rd('et151/compare.csv').set_index('model').loc['137C.I2',m]*100)<1e-8
    c=((q[dates[-1]]/q[dates[0]])**(12/33)-1)*100
    rows.append([m,dates[0],dates[-1],a,b,c,rd(Z/'accounts.csv').query("m==@m and rule=='I2'").cagr.item()])
write(pd.DataFrame(rows,columns='m start end equal33 slot33 D2_33 D2_34'.split()),'bridge')
