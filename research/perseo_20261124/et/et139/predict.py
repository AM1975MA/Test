import sys
sys.path.insert(0,'et137')
from lock import *
D=Path('et139');K=['market','date']
def blend(mu,b,w):
    lo,hi=-1-abs(b).max(),1+abs(b).max()
    for _ in range(60):
        mid=(lo+hi)/2
        if np.clip(mid+b,.001,.999)@w<mu:lo=mid
        else:hi=mid
    v=np.clip(mid+b,.001,.999)
    assert abs(v@w-mu)<1e-12
    return v
def inputs():
    x=pd.read_csv('et138/locked.csv',float_precision='round_trip')
    f=read('forecast');y=read('outcome')
    assert f[K+['ticker']].equals(y[K+['ticker']])
    x['q']=(f.p+f.down).values[x.row]
    assert x.q.between(0,1).all() and len(x)==1740
    return x,y
def train(x,y):
    results=[];log=[]
    for m,p in x.groupby('market'):
        history=[]
        for d,g in p.groupby('date'):
            past=[a for a in history if a[0]<d]
            ma=12*np.eye(4);mb=12*np.eye(5);ra=np.zeros(4);rb=np.zeros(5)
            u=n=0
            for end,h,z,t in past:
                u+=t.sum();n+=len(t)
                if len(t)==0:continue
                ma+=np.outer(h,h);ra+=h*(t.mean()-.5)
                z=z-z.mean(0)
                mb+=z.T@z/len(t);rb+=z.T@(t-t.mean())/len(t)
            ca=np.linalg.solve(ma,ra);cb=np.linalg.solve(mb,rb)
            w=g.q.values/g.q.sum()
            z=(g[['P','N','O']].values-.5)/.10
            h=np.r_[1,w@z]
            z=np.c_[z,g[['R','I']].values/10]
            A=np.clip(.5+h@ca,.02,.98);F=(u+1)/(n+2)
            B=(z-w@z)@cb
            out=g[K+['row','q','P','E','N','O','R','I']].copy()
            out['A']=A;out['F']=F;out['B']=B
            out['C']=blend(A,B,w);out['BF']=blend(F,B,w)
            results.append(out)
            log.append([m,d,len(past),max([a[0] for a in past],default=''),u,n,*ca,*cb])
            # Admit labels only after forecasting and only for a later plan.
            v=y.loc[g.row]
            if v.valid.all():
                assert v.end.nunique()==1 and v.end.iloc[0]>d
                mask=(v.up|v.dn).values
                history.append((v.end.iloc[0],h,z[mask],v.up.values[mask].astype(float)))
    return pd.concat(results),pd.DataFrame(log,columns=K+'past last up events intercept aP aN aO bP bN bO bR bI'.split())
if __name__=='__main__':
    a,l=train(*inputs())
    assert (l['last']<l.date).all()
    hist=pd.read_csv('et138/history.csv')
    v=hist.merge(a.drop_duplicates(K),on=K,validate='1:1')
    assert len(v)==len(hist) and np.allclose(v.freq,v.F)
    l.to_csv(D/'fit.csv',index=False)
    for m,g in a.groupby('market'):g.to_csv(D/(m+'.csv'),index=False)
