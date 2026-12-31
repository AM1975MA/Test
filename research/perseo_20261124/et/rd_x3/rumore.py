import numpy as np,pandas as pd,sys
from scipy.stats import t
from modello import build,model,corr,rank,P
assert __debug__
rng=np.random.default_rng(31122026)
res=[]
for rep in range(128):
    n=720;N=24
    # In assenza di segnale, i due incrementi della seduta sono indipendenti e a media nulla.
    shocks=rng.normal(0,.007,size=(n,2,N))
    v=100*np.cumprod(1+shocks.reshape(n*2,N),axis=0)
    cc=v[1::2];o=v[::2]
    base=rng.normal(0,.007,n)
    fori=rng.normal(0,.007,(n,10));fori[:,1:]-=fori[:,0,None]
    f,x,tg=build(o,cc,cc*0,base,fori)
    pred,_=model(f,x,tg['gap'],np.arange(0,n,21),rep==0)
    z=pred['F'];w=np.isfinite(z);rec={'IC_gap':np.nanmean(corr(z,tg['gap'],w))}
    for h in (5,21):
        rr=tg['y'+str(h)]
        rec['IC_'+str(h)]=np.nanmean(corr(z,rr,w))
        i=np.arange(189,n-1-h,h)
        r=rank(z[i],w[i])
        pnl=(((r>N-5)*1.-(r<=5)*1.)*rr[i]).sum(1)/5
        rec['m'+str(h)]=pnl.mean();rec['s'+str(h)]=np.mean(pnl**2)
    res.append(rec)
v=pd.DataFrame(res)
for h in (5,21):
    v['Sharpe_'+str(h)]=v['m'+str(h)]*np.sqrt(252/h/v['s'+str(h)].mean())
rows=[]
for k in ['IC_gap','IC_5','IC_21','Sharpe_5','Sharpe_21']:
    a=v[k];st=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
    rows.append(dict(metrica=k,n=len(a),media=a.mean(),t=st,p=t.sf(abs(st),len(a)-1)*2))
df=pd.DataFrame(rows).sort_values('p')
df['p_Holm']=np.minimum(1,np.maximum.accumulate(df.p.to_numpy()*np.arange(5,0,-1)))
df.to_csv(P/'rumore.csv',index=False)
print(df.to_string(index=False),flush=True)
assert df.p_Holm.min()>.05
(P/'rumore.ok').write_text('OK\n')
