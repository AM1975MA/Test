from eval150 import *
r=pd.read_csv(Q/'raw.csv');rows=[]
for m in markets:
    d=dataset(m);a,b=d['a'],d['b'];day=d['day']
    al=np.load(Q/(m+'_alerts.npz'))['alerts']
    c,_,ix=load(m);c=c[ix]
    for k in [3,11]:
        bit=bits[k];sign=1 if k==3 else -1
        i,j=np.nonzero(((d['ph'][:,:,1]&bit)>0)&(day[:,None]>='2024'))
        for n in ['full','early','joint','filter10','p30','pause10','lead10']:
            flag=np.zeros_like(d['valid'])
            flag[a,b]=(al[:,names150.index(n)]&bit)>0
            lead=np.zeros(len(i),int)
            for h in range(1,6):
                lead[(day[i-h]>='2024')&flag[i-h,j]&d['ok'][i-h,j]]=h
            row=r.query('since==2024 and m==@m and tag==@tags[@k] and model==@n').iloc[0]
            assert (lead>0).sum()==row.caught and (lead>=3).sum()==row.ahead
            use=lead>=3;t=i[use]-lead[use];u=j[use]
            prior_move=sign*(c[t,u]/c[i[use]-5,u]-1)
            assert np.isfinite(prior_move).all()
            post=sign*d['g'][t,u]>=.04
            rows.append([m,tags[k],n,row.events,row.alerts,row.tp,row.caught,row.ahead,(prior_move<=0).sum(),(prior_move<=.01).sum(),post.sum(),((prior_move<=.01)&post).sum()])
pd.DataFrame(rows,columns='m tag model events alerts tp caught ahead pre_nonpositive pre_le1 post4 clean'.split()).to_csv(Q/'timing.csv',index=False)
v=pd.read_csv(Q/'timing.csv')
print(v.groupby('model').sum(numeric_only=True).to_string())
print(v[v.model.isin(['full','early','p30'])].groupby(['tag','model']).sum(numeric_only=True).to_string())
