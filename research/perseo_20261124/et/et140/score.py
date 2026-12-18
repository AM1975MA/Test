from predict import *
from scipy.stats import rankdata
tests='A-U A-P B-always B-M X-M D-M T-M K-M J-P C-J C-rest C-Pkeep'.split()
groups=['P','U','A','corrected','J','C','rest','Pkeep','always',*sel]
def get(m):
    a=pd.read_csv(D/(m+'.csv'),float_precision='round_trip')
    y=read('outcome')
    a[['valid','up','dn']]=y.loc[a.row,['valid','up','dn']].to_numpy(bool)
    a=a[a.groupby('date').valid.transform('all')].copy()
    a['month']=a.date.str[:7]
    a['year']=a.date.str[:4]
    return a
def subset(g,k):
    if k in ['always',*sel]:
        v=g.groupby('month')
        b=v.up.sum()-v.dn.sum()
        x=v.B.first()*0+1 if k=='always' else v[k].first()
        return x[b!=0].values,(b[b!=0]>0).values
    if k in ['C','Pkeep']:g=g[g.keep]
    if k=='rest':g=g[~g.keep]
    g=g[g.up|g.dn]
    return g[{'C':'J','Pkeep':'P','rest':'J'}.get(k,k)].values,g.up.values
def counts(x,t):
    hit=.5+.5*np.sign(x-.5)*(2*t.astype(int)-1)
    return [t.sum(),hit[t].sum(),(~t).sum(),hit[~t].sum()]
def ba(a):
    u,h,d,k=np.moveaxis(a,-1,0)
    with np.errstate(divide='ignore',invalid='ignore'):return .5*(h/u+k/d)
def stats(x,t):
    n,h,d,k=counts(x,t)
    auc=(rankdata(x)@t-n*(n+1)/2)/(n*d) if n*d else np.nan
    return [n,h,d,k,.5*(h/n+k/d) if n*d else np.nan,auc,np.mean((x-t)**2) if len(x) else np.nan]
def run():
    rows=[];monthly=[];random=[];mat=[]
    rng=np.random.default_rng(14001)
    for m in markets:
        a=get(m)
        g=a[a.year>='2024']
        for period,v in [('main',g),('early',a[a.year<'2024']),*a.groupby('year')]:
            for k in groups:rows.append([m,period,k,*stats(*subset(v,k))])
        z=np.zeros((34,len(groups),4))
        for dt,v in a.groupby('month'):
            index=(int(dt[:4])-2024)*12+int(dt[5:])-1
            for j,k in enumerate(groups):
                r=counts(*subset(v,k));monthly.append([m,dt,k,*r])
                if index>=0:z[index,j]=r
        mat.append(z)
        ids=np.argsort(rng.random((1000,len(g)//10,10)),axis=2)[:,:,:5]
        ix=(ids+10*np.arange(len(g)//10)[None,:,None]).reshape(1000,-1)
        u=g.up.values[ix];d=g.dn.values[ix];x=g.J.values[ix]
        hit=.5+.5*np.sign(x-.5)
        r=.5*((u*hit).sum(1)/u.sum(1)+(d*(1-hit)).sum(1)/d.sum(1))
        random.extend([[m,i+1,v] for i,v in enumerate(r)])
    def save(name,vals,names):
        df=pd.DataFrame(vals,columns=names.split());df.to_csv(D/(name+'.csv'),index=False);return df
    s=save('summary',rows,'market period method up hit_up dn hit_dn BA AUC Brier')
    save('monthly',monthly,'market month method up hit_up dn hit_dn')
    r=save('random',random,'market path BA')
    print(s.query("period=='main'").round(4).to_string(index=False))
    print(r.groupby('market').BA.describe(percentiles=[.025,.975]))
    mat=np.array(mat)
    def diff(a):
        return np.stack([a[...,groups.index(t.split('-')[0])]-a[...,groups.index(t.split('-')[1])] for t in tests],axis=-1)
    mu=diff(ba(mat.sum(1)))
    out=[];rng=np.random.default_rng(140)
    for l in [3,6,12]:
        ids=((rng.integers(34,size=(12000,-(-34//l),1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        weights=np.zeros((12000,34))
        np.add.at(weights,(np.arange(12000)[:,None],ids),1)
        b=diff(ba(np.einsum('ij,mjsk->imsk',weights,mat,optimize=True)))
        b=b[np.isfinite(b).all((1,2))]
        se=b.std(0,ddof=1)
        assert np.all(se>0)
        c=np.quantile(abs((b-mu)/se).max((1,2)),.95)
        for i,m in enumerate(markets):
            for j,t in enumerate(tests):
                n=[(mat[i,:,groups.index(k),:].sum(1)>0).sum() for k in t.split('-')]
                out.append([m,t,l,len(b),*n,mu[i,j],mu[i,j]-se[i,j]*c,mu[i,j]+se[i,j]*c])
    h=save('bands',out,'market contrast block valid months1 months2 gain low high')
    print(h.query('low>0 or high<0').round(3))
if __name__=='__main__':run()
