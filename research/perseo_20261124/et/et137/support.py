from lock import *
f=read('forecast')
f['risk']=f.p+f.down
p=pd.read_csv('et137/pairs.csv')
rows=[]
for (m,d),g in f[f.ok&f.rep].groupby(['market','date']):
    x=g.loc[g.index.isin(p.sel)]
    y=g.drop(x.index)
    assert len(x)==10
    dist=abs(x.risk.values[:,None]-y.risk.values)
    i,j=linear_sum_assignment(np.where(dist<=.02,dist,1))
    ok=dist[i,j]<=.02
    a,b=sorted(x.risk),sorted(y.risk)
    h=k=n=0
    while h<len(a) and k<len(b):
        if abs(a[h]-b[k])<=.02:
            n+=1;h+=1;k+=1
        elif a[h]<b[k]:h+=1
        else:k+=1
    assert n==ok.sum()
    rows.extend(zip([m]*n,[d]*n,x.index.values[i[ok]],y.index.values[j[ok]],dist[i[ok],j[ok]]))
pd.DataFrame(rows,columns='market date sel ctrl distance'.split()).to_csv('et137/support.csv',index=False)
