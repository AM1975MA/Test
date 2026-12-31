from base import *
rng=np.random.default_rng(31122029)
rows=[]
for rep in range(128):
    n=1750;N=24
    o=100*np.cumprod(1+rng.normal(0,.01,(n,N)),axis=0)
    d=np.arange(798,n);s=d//21*21
    a=ratio(o[s-21],o[s-777]);rec={}
    for h in (5,21):
        u=(d+1+h<n);k=d[u]
        y=ratio(o[k+1+h],o[k+1]);v=np.isfinite(y)
        lo,mid,hi=code(a[u],v);bad=code(y,v)[0]
        rec['IC'+str(h)]=corr(a[u],y,v).mean()
        rec['eccesso'+str(h)]=(mean(bad,lo)-mean(bad,mid)).mean()
        r=(mean(y,hi)-mean(y,lo))[::h]
        rec['m'+str(h)]=r.mean();rec['s'+str(h)]=(r*r).mean()
    rows.append(rec)
v=pd.DataFrame(rows)
for h in (5,21):v['Sharpe'+str(h)]=v['m'+str(h)]*np.sqrt(252/h/v['s'+str(h)].mean())
res=[]
for key in ['IC5','IC21','Sharpe5','Sharpe21','eccesso5','eccesso21']:
    a=v[key];z=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
    res.append(dict(metrica=key,n=len(a),media=a.mean(),t=z,p=student.sf(abs(z),len(a)-1)*2))
tbl=pd.DataFrame(res).sort_values('p')
tbl['p_Holm']=np.minimum(1,np.maximum.accumulate(tbl.p.to_numpy()*np.arange(6,0,-1)))
save(tbl,'rumore')
print(tbl.to_string(index=False),flush=True)
assert tbl.p_Holm.min()>.05
# Clone sintetico a tre elementi. La scelta cambia solo quando cambia l'ADV.
r=rng.normal(size=(101,4));r[:,1]=r[:,0];r[:,2]=r[:,1]
assert np.array_equal(clones(r,[62,63],np.ones((2,4),bool),np.array([[2,3,1,1],[4,2,1,1]])),[[0,1,0,1],[1,0,0,1]])
(P/'rumore.ok').write_text('ok')
