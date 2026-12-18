from train import *
def evaluate(m):
    d=data(m);a,b=d['a'],d['b'];day=d['day'];edge=d['edge']
    v=np.load(Z/(m+'_scores.npy'));old=np.load(Q/(m+'_pred.npy'),mmap_mode='r')
    ix=np.full_like(d['mask'],-1,int);i,j=np.nonzero(d['risk']);ix[i,j]=np.arange(len(i))
    h149=np.load(P/(m+'_scores.npy'),mmap_mode='r');al=np.load(O/(m+'_alerts.npz'))['5']
    rows=[];distinct=[]
    cal=pd.read_csv(Z/'base.csv').query('market==@m')
    for t in range(np.searchsorted(day,cal.date.min())-1,np.searchsorted(day,cal.end.max())-5):
        sl=slice(edge[t],edge[t+1]);j=b[sl];u=v[sl];loc=ix[t,j];ok=loc>=0
        if not len(j):continue
        g=d['g'][t,j];f=al[t,j]
        w={'all':np.ones(len(j),bool),'148.h5':ok&((f&31)>0)&((f&7936)==0)}
        def dec(k,x,mask):
            sel=np.flatnonzero(mask);x=x[sel];n=(len(sel)+9)//10;z=np.zeros(len(j))
            if n:
                q=np.sort(x)[-n];z[sel]=(x>q)+(x==q)*((n-(x>q).sum())/(x==q).sum())
            w[k]=z
        for prefix,values,labels in [('149',h149[loc],names),('150',old[loc],['onset','early','joint'])]:
            for l,k in enumerate(labels):dec(prefix+'.'+k,values[:,l,3]-values[:,l,11],ok)
        for k,x in zip(['mag','base','sequence','relative','full','two','direct','hard','gate'],[u[:,0],*u[:,1:5].T,u[:,0]*(2*u[:,4]-1),u[:,5]-u[:,6],u[:,7]-u[:,8],np.where(u[:,4]>.5,u[:,7]-u[:,8],np.nan)]):
            dec('151.'+k,x,np.isfinite(x))
        for k,z in w.items():
            ret=z@np.nan_to_num(g)/max(1,z.sum());miss=z.astype(float)@np.isnan(g)/max(1,z.sum())
            rows.append([m,k,day[t],t%5,ret,(1+ret)*(.999**2 if z.sum() else 1)-1,ret-.10*miss,miss])
    for k,side in [(3,0),(11,1)]:
        risk=(d['risk'][a,b]&bits[k])>0;ref=np.zeros(len(a));ref[risk]=old[ix[a[risk],b[risk]],2,k]
        pr=v[:,4] if side==0 else 1-v[:,4]
        s=np.column_stack([ref,v[:,0]*pr,v[:,5+side],v[:,7+side],v[:,7+side]])
        target=((d['early'][a,b]&bits[k])>0)&((1-2*side)*d['g'][a,b]>=.04)
        valid=risk&(day[a]>='2024')&np.isfinite(d['g'][a,b]);rank=np.full_like(s,2.)
        for t in range(len(day)):
            sel=np.flatnonzero(risk[edge[t]:edge[t+1]])+edge[t]
            if len(sel):rank[sel]=np.argsort(np.argsort(-s[sel],axis=0,kind='stable'),axis=0)/len(sel)
        rank[pr<=.5,4]=2;maprow=np.full_like(ix,-1);maprow[a,b]=np.arange(len(a))
        r,c=np.nonzero(((d['ph'][:,:,1]&bits[k])>0)&(day[:,None]>='2024'))
        best=np.full((len(r),5),2.)
        for lag in [3,4,5]:
            loc=maprow[r-lag,c];use=(loc>=0)&valid[loc]&target[loc]
            best[use]=np.minimum(best[use],rank[loc[use]])
        for l,name in enumerate(['ET150','two','direct','hard','gate']):
            f=np.sort(rank[valid&~target,l]);h=np.sort(best[:,l])
            for q in np.r_[0,.001,.005,np.arange(1,21)/100,.3,.5,1.]:
                distinct.append([m,tags[k],name,q,h.searchsorted(q),f.searchsorted(q)])
    return rows,distinct
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(evaluate,markets))
    x=pd.DataFrame(sum([s[0] for s in r],[]),columns='market model date offset gross net stress missing'.split())
    x.to_csv(Z/'five_returns.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    h=x.groupby(['market','model','offset'])
    a=(h[['gross','net','stress']].agg(lambda z:(1+z).prod()).groupby(level=[0,1]).mean()**(12/33)-1)
    a['missing']=x.groupby(['market','model']).missing.mean()
    a.to_csv(Z/'five.csv')
    z=pd.DataFrame(sum([s[1] for s in r],[]),columns='m tag model q caught fp'.split());z.to_csv(Z/'distinct.csv',index=False)
    other=pd.read_csv(Z/'curve.csv').query('budget==.1')
    assert np.array_equal(z[z.q==.1].fp.values,other.fp.values)
    rows=[]
    for (m,k),v in z.groupby(['m','tag']):
        ref=v[(v.model=='ET150')&(v.q==.1)].iloc[0]
        for name,f in v.groupby('model'):
            for col in ['caught','fp']:
                if f[col].max()<ref[col]:continue
                hi=f[f[col]>=ref[col]].iloc[0];lo=f[f[col]<ref[col]].iloc[-1]
                w=(ref[col]-lo[col])/(hi[col]-lo[col])
                rows.append([m,k,name,col,*[lo[c]+w*(hi[c]-lo[c]) for c in ['caught','fp']]])
    y=pd.DataFrame(rows,columns='m tag model equal caught fp'.split());y.to_csv(Z/'distinct_match.csv',index=False)
    print(y.groupby(['equal','model']).agg({'m':'size','caught':'sum','fp':'sum'}))
