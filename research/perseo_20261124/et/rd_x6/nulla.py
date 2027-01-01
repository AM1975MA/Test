from direzione import *
import sys
def simulate(i):
    rng=np.random.default_rng(20270101+i)
    n,N=1350,30
    r=rng.normal(0,.01,(n,N))
    c=np.cumprod(1+r,axis=0)
    days=np.arange(798,n);s=days//21*21
    vol=score(r).rolling(126).std().to_numpy()[s]
    beta=score(r).rolling(126).corr(pd.Series(rng.normal(size=n))).to_numpy()[s]
    anno=ratio(c[s-21],c[s-252]);lungo=ratio(c[s-21],c[s-777])
    full=np.ones_like(anno,bool)
    x=features(*[(2*pct(u,full)-1).ravel() for u in (vol,beta,anno,lungo)])
    lag=sposta(rng.normal(0,.01,(n,9)),1)
    f=estero(r,lag)[days];lc=[z[days] for z in locali(r,rng.lognormal(15,.4,size=r.shape))]
    out=[]
    for h in (5,21):
        y=ratio(sposta(c,-1-h)[days],sposta(c,-1)[days])
        lab=labels(y,np.isfinite(y))
        t=np.arange(len(days)).repeat(N)
        pred,_=predict(x,lab.reshape(-1,3),t,np.arange(0,len(days),21),h,True,i==0)
        q=pred.reshape(len(days),N,3)
        v,hi,d=prepara(q[:,:,1],q[:,:,0],anno,lungo,lc,f)
        for k,z in d.items():
            _,g=gruppi(v,hi,z,y)
            ic=corr(z,y,g,2)
            loc=np.flatnonzero(np.isfinite(ic))[0]
            vals=pnl(z,y,g)[loc::h]
            out.append(dict(rep=i,H=h,segnale=k,IC=np.nanmean(ic),media=np.nanmean(vals),q=np.nanmean(vals**2)))
    return out
if __name__=='__main__':
    if len(sys.argv)>1:
        j=int(sys.argv[1])
        pd.DataFrame([row for i in range(j,128,4) for row in simulate(i)]).to_csv(Q6/f'null{j}.csv',index=False)
    else:
        z=pd.concat([pd.read_csv(Q6/f'null{j}.csv') for j in range(4)])
        rows=[]
        for (h,k),a in z.groupby(['H','segnale']):
            assert len(a)==128 and a.rep.nunique()==128
            for name,val in [('IC',a.IC),('Sharpe',a.media*np.sqrt(252/h/a.q.mean()))]:
                t=val.mean()*np.sqrt(len(val))/val.std(ddof=1)
                rows.append(dict(H=h,segnale=k,misura=name,rep=len(val),media=val.mean(),t=t,p=2*student.sf(abs(t),len(val)-1)))
        a=pd.DataFrame(rows).sort_values('p')
        a['Holm']=np.minimum(1,np.maximum.accumulate(a.p.to_numpy()*np.arange(len(a),0,-1)))
        print(a.head(),flush=True)
        save6(a,'rumore')
        assert a.Holm.min()>.05
        (P6/'null.ok').write_text('ok')
