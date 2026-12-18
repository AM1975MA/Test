from freeze import *
summary=[]
for m in ['USA','EU','TR']:
    p=rd(Z/'plans.csv').query('market==@m')
    z=rd(Z/'legs.csv').query("m==@m and scope=='plan'")
    v=rd(Z/('nav_'+m+'.csv'));v=v.groupby(v.date.str[:7]).first().drop(columns='date')
    r=np.log(v).diff().dropna()
    for x,y in [('C','I20'),('I2','I20'),('C','UNICA'),('C','ORIG'),('I2','UNICA'),('I20skip','I20')]:
        u=r[x]-r[y];dt=sorted(p.date.unique())
        def held(rule):return [set(z.loc[(z.date==d)&(z.rule==rule),'ticker']) for d in dt]
        sets=list(zip(held(x),held(y)))
        summary.append([m,x,y,sum(i!=j for i,j in sets),sum(len(i-j) for i,j in sets),int((u>1e-8).sum()),u.idxmin(),100*u.min(),u.idxmax(),100*u.max(),100*(u.sum()-u.min()),100*(u.sum()-u.max())])
    if not np.allclose(v.I2,v.I20):print('different',m)
write(pd.DataFrame(summary,columns='m model ref changed extra wins worst_end worst_log best_end best_log sum_ex_worst sum_ex_best'.split()),'diagnostic')
