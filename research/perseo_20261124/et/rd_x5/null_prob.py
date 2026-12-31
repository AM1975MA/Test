from logit import *
assert (P/'rumore.ok').exists()
import sys
batch=int(sys.argv[1]) if len(sys.argv)>1 else 0
rng=np.random.default_rng(31122030+batch)
results=[]
for rep in range(128):
    n=1350;N=24;days=np.arange(798,n);s=days//21*21
    z=rng.normal(0,.01,(n,N));o=np.cumprod(1+z,axis=0)
    a=ratio(o[s-21],o[s-777]);w=np.ones_like(a,bool)
    f=[pd.DataFrame(z).rolling(126).std().to_numpy()[s],
        pd.DataFrame(z).rolling(126).corr(pd.Series(rng.normal(size=n))).to_numpy()[s],
        ratio(o[s-21],o[s-252]),a]
    x=features(*[(2*pct(u,w)-1).ravel() for u in f])
    rec={}
    for h in (5,21):
        y=ratio(sposta(o,-1-h)[days],sposta(o,-1)[days]);v=np.isfinite(y);lab=labels(y,v)
        ts=np.arange(len(days)).repeat(N)
        p,_=predict(x,lab.reshape(-1,3),ts,np.arange(0,len(days),21),h,True,rep==0)
        q=p.reshape(len(days),N,3);use=np.isfinite(q[:,:,0])&v
        for i,k in enumerate(events):rec[k+str(h)]=np.nanmean(corr(q[:,:,i],lab[:,:,i],use))
        low,_,top=code(q[:,:,0],use)
        ids=np.where(use.any(1))[0][::h]
        pnl=(mean(y,low)-mean(y,top))[ids]
        rec['m'+str(h)]=pnl.mean();rec['s'+str(h)]=(pnl**2).mean()
    results.append(rec)
v=pd.DataFrame(results)
if batch:
    v.to_csv(Q/f'null{batch}.csv',index=False)
    sys.exit(0)
for h in (5,21):v['Sharpe'+str(h)]=v['m'+str(h)]*np.sqrt(252/h/v['s'+str(h)].mean())
rows=[]
for k in [x for x in v if x not in ('m5','s5','m21','s21')]:
    a=v[k];z=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
    rows.append(dict(metrica=k,n=len(a),media=a.mean(),t=z,p=student.sf(abs(z),len(a)-1)*2))
df=pd.DataFrame(rows).sort_values('p')
df['p_Holm']=np.minimum(1,np.maximum.accumulate(df.p.to_numpy()*np.arange(len(df),0,-1)))
save(df,'rumore_prob');print(df.to_string(index=False),flush=True)
assert df.p_Holm.min()>.05
(P/'prob.ok').write_text('ok')
