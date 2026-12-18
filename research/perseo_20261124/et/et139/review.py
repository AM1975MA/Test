from score import *
from scipy.optimize import brentq
from scipy.stats import rankdata
x,y=inputs()
z=load()
rows=[]
for m,p in x.groupby('market'):
    pred=pd.read_csv(D/(m+'.csv'),float_precision='round_trip').set_index('row')
    old=[]
    for d,g in p.groupby('date'):
        v=pred.loc[g.row];w=v.q.values
        assert np.array_equal(v.R,g.R)
        H=[np.eye(4)*np.sqrt(12)];L=[np.zeros(4)]
        M=[np.eye(5)*np.sqrt(12)];T=[np.zeros(5)]
        for end,h,X,t in old:
            if end>=d or not len(t):continue
            H.append(h[None,:]);L.append(np.array([t.mean()-.5]))
            M.append((X-X.mean(0))/np.sqrt(len(t)));T.append((t-t.mean())/np.sqrt(len(t)))
        ca=np.linalg.lstsq(np.vstack(H),np.concatenate(L),rcond=None)[0]
        cb=np.linalg.lstsq(np.vstack(M),np.concatenate(T),rcond=None)[0]
        f=10*g[['P','N','O']].values-5
        h=np.r_[1,np.average(f,axis=0,weights=w)]
        X=np.c_[f,g[['R','I']].values*.1]
        A=np.clip(ca@h+.5,.02,.98)
        B=X@cb;B-=np.average(B,weights=w)
        assert np.allclose(v.A,A,atol=1e-10,rtol=0) and np.allclose(v.B,B,atol=1e-10,rtol=0)
        shift=brentq(lambda a:np.average(np.clip(B+a,.001,.999),weights=w)-A,-10,10)
        assert np.allclose(np.clip(B+shift,.001,.999),v.C,atol=1e-10,rtol=0)
        lab=y.loc[g.row]
        if not lab.valid.all():continue
        mask=(lab.up|lab.dn).values
        old.append((lab.end.iloc[0],h,X[mask],lab.up.values[mask].astype(float)))
main=z[z.date>='2024']
for m,g in main.groupby('market'):
    for k in ['A','BF','C','P','E']:
        u=g[g.up.astype(bool)][k];l=g[g.dn.astype(bool)][k]
        rows.append([m,k,len(u),sum(u>.5),len(l),sum(l<.5),sum(g[k]<.5),len(g),g[k].min(),g[k].max(),u.mean(),l.mean(),(rankdata(np.r_[u,l])[:len(u)].sum()-len(u)*(len(u)+1)/2)/(len(u)*len(l))])
        for d,h in g.groupby('date'):
            t=h.up.values.astype(int)+h.dn.values.astype(int)
            if t.sum()==0:continue
            e=h[k].values[t>0]-h.up.values[t>0].astype(int)
            ref=np.mean(e)**2+np.var(e)
            assert np.isclose(ref,np.mean(e**2))
r=pd.DataFrame(rows,columns='market method up correct_up dn correct_dn negative_calls selections minimum maximum mean_up mean_dn pooled_auc'.split())
r.to_csv(D/'counts.csv',index=False)
print(r.round(4).to_string(index=False))
