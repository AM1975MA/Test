from modello import *
from scipy.stats import t
def relative(y,eligible):
    v=np.isfinite(y)&eligible
    n=v.sum(1)
    avg=np.divide(np.where(v,y,0.).sum(1),n,out=np.full(len(n),np.nan),where=n>=10)
    return y-avg[:,None]
def test():
    rng=np.random.default_rng(31122027)
    checks=[]
    for rep in range(128):
        n=1100;N=24
        val=100*np.cumprod(1+rng.normal(0,.007,size=(2*n,N)),axis=0)
        c=val[1::2];o=val[::2]
        x=rng.normal(0,.007,(n,10));x[:,1:]-=x[:,0,None]
        f,x,tg=build(o,c,c*0,rng.normal(0,.007,n),x)
        row={}
        for h in (5,21):
            y=tg['y'+str(h)]
            pr,_=model(f,x,relative(y,np.ones_like(o,bool)),np.arange(0,n,21),rep==0,h,True)
            z=pr['F'];w=np.isfinite(z)
            row['IC'+str(h)]=np.nanmean(corr(z,y,w))
            i=np.arange(588,n-1-h,h);assert w[i].all()
            r=rank(z[i],w[i])
            pnl=(((r>N-5)*1.-(r<=5)*1.)*y[i]).sum(1)/5
            row['m'+str(h)]=pnl.mean();row['s'+str(h)]=np.mean(pnl**2)
        checks.append(row)
    v=pd.DataFrame(checks)
    for h in (5,21):v['Sharpe'+str(h)]=v['m'+str(h)]*np.sqrt(252/h/v['s'+str(h)].mean())
    rows=[]
    for key in ['IC5','IC21','Sharpe5','Sharpe21']:
        a=v[key];z=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
        rows.append(dict(metrica=key,n=len(a),media=a.mean(),t=z,p=t.sf(abs(z),len(a)-1)*2))
    tbl=pd.DataFrame(rows).sort_values('p')
    tbl['p_Holm']=np.minimum(1,np.maximum.accumulate(tbl.p.to_numpy()*np.arange(4,0,-1)))
    tbl.to_csv(P/'rumore_diretto.csv',index=False)
    print(tbl.to_string(index=False),flush=True)
    assert tbl.p_Holm.min()>.05
    (P/'diretto.ok').write_text('OK\n')
if __name__=='__main__':test()
