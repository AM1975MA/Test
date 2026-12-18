from draw import *
from itertools import product
data,log,pos=draw()
y=read('outcome')
v=np.where(y.valid,y.up.astype(float)-y.dn.astype(float),np.nan)
t=pd.read_csv(D/'summary.csv');t=t[t.holm.notna()].copy()
paths=pd.read_csv(D/'paths.csv')
for m,g in t.groupby('market'):
    qs=paths[paths.market==m]
    allv=[];blocks=np.zeros(6)
    for (a,d),(ids,r,i,u,h,p,s) in data.items():
        if m!=a or d<'2024' or np.isnan(v[r]).any():continue
        obs=v[r].sum()*10
        r2=50*v[r[:2]].sum()
        delta=50*(v[i[:2]].sum()-v[r[:2]].sum())
        blocks[(int(d[:4])-2024)*2+int(d[5:7]>='07')]+=delta
        allv.append([np.nanmean(v[u],axis=1)*100,np.nanmean(v[h],axis=1)*100,50*v[p[:,:2]].sum(1),s*delta,
                     np.nan_to_num(v[u],nan=1).sum(1)*10,np.nan_to_num(v[h],nan=1).sum(1)*10,
                     np.full(B,obs),np.full(B,r2),np.full(B,delta)])
    z=np.mean(allv,axis=0)
    assert np.allclose(z[:4].T,qs.iloc[:,2:],atol=1e-7,rtol=0)
    exact=np.array(list(product([-1,1],repeat=6)))@blocks/len(allv)
    for k,row in g.iterrows():
        j=int(row.test)-1
        assert abs(z[[6,6,7,8][j],0]-row.obs)<1e-8
        x=z[4+j] if j<2 else z[j]
        t.loc[k,'adverse_tail']=(1+(x>=row.obs-1e-10).sum())/1001
        if j==3:t.loc[k,'exact_swap']=(exact>=row.obs-1e-10).mean()
        if j==2:t.loc[k,'exact_perm_mean']=z[6,0]
q=t.sort_values('adverse_tail')
t.loc[q.index,'adverse_holm']=np.minimum(1,np.maximum.accumulate(q.adverse_tail.values*np.arange(12,0,-1)))
t.to_csv(D/'review.csv',index=False)
print(t[['market','test','adverse_tail','adverse_holm','exact_swap']].round(4).to_string(index=False))
