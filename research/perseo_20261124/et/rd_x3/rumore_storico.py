from modello import *
from scipy.stats import t
rng=np.random.default_rng(31122028)
runs=[]
for rep in range(128):
    n=1750;N=24
    o=100*np.cumprod(1+rng.normal(0,.01,(n,N)),axis=0)
    d=np.arange(798,n);s=d//21*21
    a=ratio(o[s-21],o[s-777])
    row={}
    for h in (5,21):
        u=(d+1+h<n);k=d[u]
        y=ratio(o[k+1+h],o[k+1])
        w=np.isfinite(y)
        row['IC'+str(h)]=corr(a[u],y,w).mean()
        r=rank(a[u],w)[::h]
        p=(((r>N-5)*1.-(r<=5)*1.)*y[::h]).sum(1)/5
        row['m'+str(h)]=p.mean();row['s'+str(h)]=(p*p).mean()
    runs.append(row)
v=pd.DataFrame(runs)
for h in (5,21):v['Sharpe'+str(h)]=v['m'+str(h)]*np.sqrt(252/h/v['s'+str(h)].mean())
rows=[]
for key in ['IC5','IC21','Sharpe5','Sharpe21']:
    a=v[key];z=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
    rows.append(dict(metrica=key,n=len(a),media=a.mean(),t=z,p=t.sf(abs(z),len(a)-1)*2))
tbl=pd.DataFrame(rows).sort_values('p')
tbl['p_Holm']=np.minimum(1,np.maximum.accumulate(tbl.p.to_numpy()*np.arange(4,0,-1)))
tbl.to_csv(P/'rumore_storico.csv',index=False)
print(tbl.to_string(index=False),flush=True)
assert tbl.p_Holm.min()>.05
(P/'storico.ok').write_text('OK\n')
