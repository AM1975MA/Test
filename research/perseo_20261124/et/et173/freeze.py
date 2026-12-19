"""ET173. Only pre-open columns, reference identities and lagged covariates."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
sys.path[:0]=['et172','et166']
from train import beta
from data import load,prices
D=Path('et173')
def save(df,name):
    df.to_csv(D/(name+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
def distance(x,y):
    return np.array([np.log(s[x]/s[y])/np.log(1.25),(B[x]-B[y])/.25,(C[x]-C[y])/.35])
def comparable(x,y):
    return valid[x]&valid[y]&(g[x]==g[y])&(np.abs(distance(x,y)).max(axis=0)<=1)
F=load('forecast')
assert F.ok.sum()==84278
FF=[];PP=[];plans=[];eligible=[]
for m in ['USA','EU','TR']:
    dates,names,o,c,v=prices(m)
    del o,v
    c[c<=0]=np.nan
    f=F[F.ok&(F.market==m)]
    P=pd.read_csv(f'q172/inputs/Perseo_F29/frozen/plans/{m}_F7.csv',index_col='date')
    pred=np.load(f'et172/{m}20.npy',mmap_mode='r')
    starts=np.r_[0,np.flatnonzero(np.diff(pred[:,0]))+1]
    assert len(starts)==34
    for j,d in list(enumerate(sorted(f.date.unique())))[24:]:
        sub=f[f.date==d].sort_values('ticker').reset_index(drop=True)
        a=np.load(f'et165/{m}{j}.npz');g=a['g'];ids=a['tick'];i=int(a['first'])
        assert dates[i]==pd.Timestamp(d) and np.array_equal(names[ids],sub.ticker)
        z=pred[starts[j-24]:starts[j-24]+len(ids)]
        assert (z[:,0]==j).all() and (z[:,1]==i).all() and (z[:,2]==ids).all() and (z[:,3]==g).all()
        lag=np.diff(np.log(c[i-121:i,ids]),axis=0)
        assert len(lag)==120
        fam=sub.family_id.to_numpy()
        _,ix,cnt=np.unique(fam,return_inverse=True,return_counts=True)
        W=csr_matrix((1/cnt[ix],(g,np.arange(len(g)))))
        num=(W@np.nan_to_num(lag).T).T;den=(W@np.isfinite(lag).astype(float).T).T
        M=num.sum(1,keepdims=True)/den.sum(1,keepdims=True).clip(1)
        G=num/np.where(den>0,den,np.nan)
        G-=M*beta(G,M)
        B=beta(lag,M);C=beta(lag-M*B,G[:,g])
        s=z[:,4];R=z[:,11];rep=(sub.rep&(sub.position>0)).to_numpy()
        assert np.allclose(s,np.nan_to_num(np.nanstd(lag[-60:],axis=0).clip(.00001,.2),nan=.01))
        assert not sub[rep].family_id.duplicated().any()
        n120=np.isfinite(lag).sum(0);n60=np.isfinite(lag[-60:]).sum(0)
        valid=(n120>=100)&(n60>=50)&np.isfinite(B+C+R+s)&(s>0)
        origin=P.loc[d];base=[origin.a,origin.b]
        assert origin.known<d and set(sub[sub.f7].ticker)==set(base)
        held=pd.Index(sub.ticker).get_indexer(base);assert min(held)>=0
        frame=sub[['market','date','ticker','family_id','position','rep','f7']].copy()
        frame=frame.assign(j=j,loc=np.arange(len(frame)),idx=ids,group=g,bm=B,bg=C,sig=s,n60=n60,n120=n120,valid=valid,R=R,direct=z[:,12],combined=z[:,9:12].sum(1),lag_date=dates[i-1])
        FF.append(frame)
        n=0
        for group in np.unique(g):
            pool=np.flatnonzero((g==group)&rep&valid)
            x,y=np.triu_indices(len(pool),1);x,y=pool[x],pool[y]
            ok=comparable(x,y); x,y=x[ok],y[ok]
            if not len(x):continue
            assert np.all(fam[x]!=fam[y])
            PP.append(pd.DataFrame(dict(m=m,j=j,x=x,y=y)))
            n+=len(x)
        alternatives=[]
        for k,x in enumerate(held):
            pool=np.flatnonzero(rep&~np.isin(fam,fam[held]))
            pool=pool[comparable(x,pool)]
            for y in pool:
                alternatives.append((k,x,y,R[y]-R[x],np.sum(distance(x,y)**2),sub.position[y],sub.ticker[y]))
        alt=pd.DataFrame(alternatives,columns='slot x y margin dist pos challenger'.split())
        row=dict(m=m,j=j,date=d,known=origin.known,a=base[0],b=base[1],N=len(g),reps=rep.sum(),risk_reps=(rep&valid).sum(),pairs=n,options=len(alt),change=False,slot=-1,old='',new='',near='',margin=np.nan,distance=np.nan)
        if len(alt):
            eligible.append(alt.assign(m=m,j=j))
            best=alt.sort_values(['margin','pos','challenger','slot'],ascending=[False,True,True,True]).iloc[0]
            row.update(margin=best.margin,distance=best.dist)
            if best.margin>.003:
                near=alt[alt.slot==best.slot].sort_values(['dist','pos','challenger']).iloc[0]
                row.update(change=True,slot=best.slot,old=base[best.slot],new=best.challenger,near=near.challenger)
        plans.append(row)
save(pd.concat(FF),'features');save(pd.concat(PP),'pairs');save(pd.concat(eligible),'options')
p=pd.DataFrame(plans)
p.to_csv(D/'choices.csv',index=False)
assert len(p)==102 and p.groupby('m').size().eq(34).all()
print(p.groupby('m')[['N','reps','risk_reps','pairs','options','change']].sum())
print(p.groupby('m').agg(matched_months=('pairs',lambda x:sum(x>0)),menus=('options',lambda x:sum(x>0))))
