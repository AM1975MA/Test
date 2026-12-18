from fit147 import *
from scipy.stats import rankdata
def save(x,k):x.to_csv('et147s/'+k+'.csv',index=False,float_format='%.10g')
def read(n):return pd.read_csv(n+'/pred.csv.gz',float_precision='round_trip').set_index('row')
def joined():
    a=data()
    p=read('et147s');b=read('et144');d=read('et145');e=read('et146')
    assert set(p.index)==set(a[a.date>='2024'].index)==set(b.index)==set(d.index)==set(e.index)
    v=a.loc[p.index,['valid','gain','pct','up','dn','P','sign','q','tail','family_id','end']]
    v=v.join(p)
    v['ref_dn']=b.fall;v['ref_up']=b.AB;v['ref_mid']=1-b.A
    v['ref_pct']=b.C;v['ref_ret']=b.D
    v['D145']=d.D;v['angle146']=e.omega
    for name in models+['avg','ref']:v[name+'_net']=v[name+'_up']-v[name+'_dn']
    return v
def run(a):
    rows=[];probs=[]
    cols=[m+'_'+k for m in models+['avg','ref'] for k in ['pct','ret','net']]+['ltr','P','sign','D145','angle146']
    for (m,d),v in a.groupby(['market','date']):
        for k in [0,20,10,5,2]:
            b=v if not k else v[v.rankR<=k]
            g=b[b.valid];n=len(g)
            y=g.gain.values
            i,j=np.triu_indices(n,1)
            l,h=np.where(y[i]>y[j],i,j),np.where(y[i]>y[j],j,i)
            ok=y[l]!=y[h];l=l[ok];h=h[ok]
            q=g.q.values
            near=abs(q[l]-q[h])<=.05
            ext=near&g.up.values[l]&g.dn.values[h]
            key=dict(m=m,date=d,k=k,N=len(b),n=n,pairs=len(l),near=near.sum(),ext=ext.sum())
            z=g[cols].values
            ranks=rankdata(np.c_[y,z],axis=0) if n>=2 else None
            if n>=2:
                ranks=ranks-ranks.mean(axis=0)
                den=np.linalg.norm(ranks,axis=0)
                with np.errstate(invalid='ignore'):corr=(ranks[:,0]@ranks[:,1:])/(den[0]*den[1:])
            else:corr=np.full(len(cols),np.nan)
            def concord(i,j):
                if not len(i):return np.full(len(cols),np.nan)
                tot=np.zeros(len(cols))
                for start in range(0,len(i),25000):
                    sl=slice(start,start+25000)
                    tot+=np.sign(z[i[sl]]-z[j[sl]]).sum(axis=0)
                return .5+.5*tot/len(i)
            vals=np.array([corr,concord(l,h),concord(l[near],h[near]),concord(l[ext],h[ext])]).T
            for name,(rho,cc,sim,opp) in zip(cols,vals):
                rows.append(dict(**key,model=name,rho=rho,cc=cc,sim=sim,opp=opp))
            target=1+g.up.astype(int).values-g.dn.astype(int).values
            for name in models+['avg','ref']:
                f=g[[name+'_'+c for c in ['dn','mid','up']]].values
                assert np.allclose(f.sum(axis=1),1) and (f>=-1e-12).all()
                if n:
                    bs=((f-np.eye(3)[target])**2).sum(axis=1).mean()
                    loss=-np.log(np.clip(f[np.arange(n),target],1e-15,1)).mean()
                    ret=abs(g[name+'_ret']-g.gain).mean()
                    pct=abs(g[name+'_pct']-g.pct).mean()
                else:bs=loss=ret=pct=np.nan
                probs.append(dict(**key,model=name,brier=bs,logloss=loss,mae_ret=ret,mae_pct=pct))
    r=pd.DataFrame(rows);p=pd.DataFrame(probs)
    for x,n,metrics in [(r,'rank',['rho','cc','sim','opp']),(p,'prob',['brier','logloss','mae_ret','mae_pct'])]:
        for m,g in x.groupby('m'):save(g,n+'_'+m)
        h=x.groupby(['m','k','model'])
        save(h[['N','n','pairs','near','ext']].sum().join(h[metrics].mean()).join(h[metrics].count().add_suffix('_months')).reset_index(),n)
    return r,p
def bands(r,p):
    rng=np.random.default_rng(147);out=[]
    for l in [3,6,12]:
        idx=((rng.integers(34,size=(12000,(33+l)//l,1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.array([np.bincount(i,minlength=34) for i in idx])
        for m in ['USA','EU','TR']:
            diff={}
            for k in [0,20]:
                t=r[(r.m==m)&(r.k==k)].pivot(index='date',columns='model',values='cc')
                v=p[(p.m==m)&(p.k==k)]
                for c in ['brier','mae_ret','mae_pct']:
                    z=v.pivot(index='date',columns='model',values=c)
                    diff[k,c]=z.ref-z.avg
                for c in ['avg_pct','ltr']:
                    for b in ['ref_pct','D145','angle146']:diff[k,c+' vs '+b]=t[c]-t[b]
            x=pd.DataFrame(diff).sort_index()
            assert x.shape==(34,18)
            n=x.count().values;mu=x.mean().values
            den=w@x.notna().values.astype(float)
            with np.errstate(invalid='ignore'):boot=(w@x.fillna(0).values)/den
            keep=n>=24
            ok=np.isfinite(boot[:,keep]).all(axis=1)
            sd=boot[ok][:,keep].std(axis=0,ddof=1)
            assert min(sd)>0
            q=np.quantile(np.max(abs((boot[ok][:,keep]-mu[keep])/sd),axis=1),.95)
            half=np.full(len(n),np.nan);half[keep]=sd*q
            for i,(k,c) in enumerate(x):out.append([m,k,l,c,n[i],mu[i],mu[i]-half[i],mu[i]+half[i],12000-ok.sum()])
    save(pd.DataFrame(out,columns='m k block metric months delta low high omitted'.split()),'bands')
if __name__=='__main__':bands(*run(joined()))
