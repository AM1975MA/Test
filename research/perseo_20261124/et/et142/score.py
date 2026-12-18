from freeze import *
from scipy.stats import rankdata
def sample():
    p=pd.read_csv(D/'predictions.csv',float_precision='round_trip')
    b=pd.read_csv('et140/monthly.csv').query("method=='B'")
    p['month']=p.date.str[:7]
    s=p.merge(b[['market','month','up','dn']],on=['market','month'],validate='1:1')
    s=s[s.up+s.dn==1].copy()
    s['year']=s.date.str[:4]
    return s
def measure(x,t):
    n=t.sum();d=len(t)-n
    hits=(.5+.5*np.sign(x-.5)*(2*t-1))
    u=hits[t==1].sum();v=hits[t==0].sum()
    return np.array([n,d,u,v,.5*(u/n+v/d) if n*d else np.nan,(rankdata(x)@t-n*(n+1)/2)/(n*d) if n*d else np.nan,np.mean((x-t)**2)])
def run():
    s=sample();rows=[];switch=[];tensor=[]
    for m in markets:
        a=s[s.market==m];g=a[a.year>='2024']
        times=pd.period_range('2024-01','2026-10',freq='M').astype(str).get_indexer(g.month)
        assert (times>=0).all()
        delta=[]
        for ref,cols in refs.items():
            for n in adds:
                if n in cols:continue
                k=ref+'_'+n
                for period,v in [('main',g),('early',a[a.year<'2024']),*a.groupby('year')]:
                    t=v.up.values;x=v[k].values;b=v[ref].values
                    old=measure(b,t);new=measure(x,t)
                    sign=np.sign(x-.5);base=np.sign(b-.5)
                    diff=(sign-base)*(2*t-1)*.5
                    rows.append([m,ref,n,period,*new,*old[2:],*(new[4:]-old[4:]),(diff>0).sum(),(diff<0).sum()])
                    if period=='main':
                        for j in np.flatnonzero(diff):switch.append([m,ref,n,v.date.iloc[j],t[j],b[j],x[j],diff[j]])
                        if ref!='withW' and len(n)==1:delta.append(diff)
        arr=np.zeros((34,12));arr[times,:2]=g[['up','dn']];arr[times,2:]=np.array(delta).T
        tensor.append(arr)
    def save(name,vals,cols):
        r=pd.DataFrame(vals,columns=cols.split());r.to_csv(D/(name+'.csv'),index=False);return r
    r=save('summary',rows,'market ref feature period up dn hit_up hit_dn BA AUC Brier base_up base_dn base_BA base_AUC base_Brier gain dAUC dBrier better worse')
    save('switches',switch,'market ref feature date up base score improvement')
    mat=np.array(tensor);rng=np.random.default_rng(142)
    def calc(w):
        den=w@mat[:,:,:2].transpose(1,0,2).reshape(34,6)
        good=(den>0).all(1);den=den[good].reshape(-1,3,2)
        weights=.5*np.einsum('bmc,mtc->bmt',1/den,mat[:,:,:2])*w[good,None,:]
        return np.einsum('bmt,mtk->bmk',weights,mat[:,:,2:]).reshape(len(weights),30)
    mu=calc(np.ones((1,34)))[0]
    main=r[(r.period=='main')&(r.ref!='withW')&(r.feature.str.len()==1)].copy()
    assert np.allclose(mu,main.gain)
    rows=[]
    for l in [3,6,12]:
        ids=((rng.integers(34,size=(12000,-(-34//l),1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.zeros((12000,34));np.add.at(w,(np.arange(12000)[:,None],ids),1)
        b=calc(w);se=b.std(0,ddof=1);ok=se>1e-12
        c=np.quantile(abs((b[:,ok]-mu[ok])/se[ok]).max(1),.95)
        for i,k in enumerate(main.itertuples()):
            d=c*se[i] if ok[i] else np.nan
            rows.append([k.market,k.ref,k.feature,l,len(b),mu[i],mu[i]-d,mu[i]+d])
    h=save('bands',rows,'market ref feature length valid gain low high')
    print(main[['market','ref','feature','base_BA','BA','gain','dAUC','dBrier','better','worse']].round(4).to_string(index=False))
    print(h.query('low>0 or high<0 or low!=low').round(4))
if __name__=='__main__':run()
