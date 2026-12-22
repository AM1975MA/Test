from modello import *
q=dict(np.load(tmp/'stime.npz'))
p=q['pred'][:,test]
r=q['Y'][test]
s=q['S'][test]
D=dates[ix[test]]
old=pd.read_csv('eq02/out/A/coppie.csv')
jj=pd.Index(names).get_indexer(old[['a','b']].values.ravel()).reshape(-1,2)
assert (jj>=0).all()
def order(x):
    return np.array([np.lexsort((names,-row)) for row in x])
def take(x,j):
    return x[np.arange(len(test))[:,None],j]
stats=[]
for h in [1,2,3]:
    for mode in ['B','TCM','TCMH','vol63']:
        if mode=='vol63':
            vol=np.stack([np.diff(np.log(c[k-64:k]),axis=0).std(axis=0) for k in ix[test]])
            measures={'ampiezza':vol}
        else:
            prob=p[modes.index(mode)]
            up=prob[:,:,3+h:].sum(axis=2)
            down=prob[:,:,:4-h].sum(axis=2)
            measures={'ampiezza':up+down,'verso':up/(up+down)}
        for task,f in measures.items():
            ordered=order(f)
            for tag,ids in [('alto',ordered[:,:100]),('basso',ordered[:,-100:])]:
                y=take(r,ids)
                large=abs(y)>=h/10
                valid=large if task=='verso' else np.ones_like(y,bool)
                outcome=(y>0) if task=='verso' else large
                stats.append(dict(model=mode,threshold=10*h,task=task,decile=tag,n=valid.sum(),
                    hits=outcome[valid].sum(),observed=outcome[valid].mean(),
                    forecast=take(f,ids)[valid].mean() if mode!='vol63' else np.nan))
save(stats,'decili')
allrows=[]
for t,day in enumerate(D):
    for u in jj[t]:
        T,C,M=s[t,u]
        allrows.append(dict(date=day,ticker=names[u],T=T,C=C,M=M,loss=r[t,u]<0,realized=r[t,u],
            any_bear=int(min(T,C,M)<0),all_bull=int(min(T,C,M)>0)))
save(allrows,'coppie_precedenti')
# Copertura delle diverse fasi. Ogni data conta una sola volta.
rows=[]
for yy in [0,2024,2025,2026]:
    dg=pd.DataFrame(allrows)
    if yy:dg=dg[dg.date.dt.year==yy]
    for level in ('T','C','M','any_bear','all_bull'):
        for state,v in dg.groupby(level):
            rows.append(dict(year=yy,level=level,state=state,months=v.date.nunique(),n=len(v),losses=v.loss.sum(),
                mean=v.realized.mean(),median=v.realized.median()))
save(rows,'diagnosi')
print('OK',len(stats),len(rows))
