from modelli import *
from movimento import RES,SNAP,MOVE
from sklearn.linear_model import LogisticRegression
from scipy.stats import rankdata
ORIG7=['mov_rialzi21','mov_efficienza21','mov_residuo21','mov_inversione5','volumi_pressione21','volumi_anomalia5','volumi_divergenza21']
BLOCKS={'Q':[],'R1':[['r1']],'R':[RES],'Foto':[RES,SNAP],'Tutto':[RES,SNAP,MOVE],
        'SolaFase':[SNAP,MOVE],'Errore':[['e1']],'PermR':[RES],'PermT':[RES,SNAP,MOVE],
        'FaseR':[RES,MOVE[-3:]],'Moto':[RES,MOVE[:-3]]}
CORE=['Q','R1','R','Foto','Tutto']
@lru_cache(None)
def tables():
    f=pd.read_csv(O/'variabili.csv.gz',parse_dates=['date'],float_precision='round_trip');d=rose()
    assert f[K].equals(d[K]) and len(f)==2651
    ref=mat('Q')
    mix=np.arange(len(d));rng=np.random.default_rng(2101)
    for _,g in d.groupby(G):mix[g.index]=rng.permutation(g.index)
    extra={};ridge={}
    for name,blocks in BLOCKS.items():
        add=[]
        for block in blocks:
            b=f[block].to_numpy(dtype=float)
            add+=[np.nan_to_num(b),~np.isfinite(b).all(1,keepdims=True)]
        x=np.column_stack(add) if add else np.empty((len(f),0))
        extra[name]=np.column_stack([ref,x[mix] if name.startswith('Perm') else x])
        if name not in CORE:continue
        raw=pd.concat([d[G+ORIG7],f[sum(blocks,[])]],axis=1).loc[d.position>0]
        group=raw.groupby(G)[ORIG7+sum(blocks,[])]
        vals=((2*group.rank()-(group.transform('count')+1))/9).fillna(0.)
        centered=vals-vals.groupby([raw[k] for k in G]).transform('mean')
        ridge[name]=centered.reindex(d.index).to_numpy()
    return extra,ridge
def model(z):
    h,name,seed=z
    x=tables()[0][name];test,cuts=dati(h)
    p=np.full(2651,np.nan);rr=p.copy()
    for i,j,w,y,info in cuts:
        p[j],rr[j]=pred(x[i],x[j],y,w,seed)
    assert np.isfinite(p[test.index]).all() and np.isfinite(rr[test.index]).all()
    return h,name+('' if seed==SEED else '_'+str(seed)),p[test.index],rr[test.index]
def linear(h):
    test,cuts=dati(h); d=rose()
    a,b=tables();q=test.copy();p=test[test.position>0].copy()
    for i,j,w,y,info in cuts:
        for name in CORE:
            x=a[name];avg=w@x[i];sd=np.sqrt(w@((x[i]-avg)**2));sd[sd<1.e-9]=1.
            log=LogisticRegression(C=10.,max_iter=600,tol=1.e-10,solver='lbfgs')
            log.fit((x[i]-avg)/sd,y>0,sample_weight=w)
            assert log.n_iter_[0]<600
            q.loc[j,name]=log.predict_proba((x[j]-avg)/sd)[:,1]
        mask=d.position.iloc[i].to_numpy()>0;tr=i[mask];te=j[d.position.iloc[j].to_numpy()>0]
        t=d.iloc[tr][G].assign(y=y[mask])
        w=1/(3*t.groupby('market').date.transform('nunique')*t.groupby(G).market.transform('size')).to_numpy()
        yy=(t.y-t.groupby(G).y.transform('mean')).to_numpy()
        assert len(te)%10==0 and len(tr)%10==0
        for name in CORE:
            x=b[name];Z=x[tr].T*w
            beta=np.linalg.solve(Z@x[tr]+.1*np.eye(x.shape[1]),Z@yy)
            p.loc[te,name]=x[te]@beta
    assert q[CORE].notna().all().all() and p[CORE].notna().all().all()
    return q,p
def main():
    fr={h:dati(h)[0].copy() for h in HS}
    save(pd.DataFrame([info for h in HS for *_,info in dati(h)[1]]),'stime.csv')
    jobs=[(h,key,SEED) for key in BLOCKS for h in HS]+[(h,key,seed) for seed in [11,37] for key in CORE for h in ['M','21']]
    tables()
    with ProcessPoolExecutor(max_workers=6) as pool:
        for i,(h,name,p,ret) in enumerate(pool.map(model,jobs)):
            fr[h][name]=p;fr[h]['r_'+name]=ret
            if (i+1)%4==0:print(i+1,len(jobs),name,flush=True)
        a,b=zip(*pool.map(linear,HS))
    q=pd.concat(a);r=pd.concat(b);z=pd.concat(fr.values())
    ar=pd.read_csv(D/'Q3.csv.gz',parse_dates=['date'],float_precision='round_trip')
    k=r[r.h=='5'].merge(ar,on=K,validate='1:1'); assert len(k)==len(ar)==len(r[r.h=='5'])
    np.testing.assert_allclose(k.Q,k.ridge,atol=1.e-12,rtol=0.)
    ref=pd.read_csv(D/'Q18.csv.gz',parse_dates=['date'],dtype={'h':str},float_precision='round_trip')
    par=z.merge(ref,on=K+['h'],validate='1:1',suffixes=['','_old'])
    assert len(z)==len(par)==len(ref)==7520
    np.testing.assert_allclose(par.Q,par.Q_old,atol=1.e-12,rtol=0.)
    np.testing.assert_allclose(par.r_Q,par.r_Q_old,atol=1.e-12,rtol=0.)
    save(pd.DataFrame([dict(nQ2=len(par),p=(par.Q-par.Q_old).abs().max(),r=(par.r_Q-par.r_Q_old).abs().max(),nQ3=len(k),ridge=(k.Q-k.ridge).abs().max())]),'parita.csv')
    for s,df in [('alberi',z),('logistica',q),('ridge',r)]:
        assert (df.latest<df.cut).all() and (df.cut<=df.date).all()
        save(df,'previsioni_'+s+'.csv.gz')
if __name__=='__main__':main()
