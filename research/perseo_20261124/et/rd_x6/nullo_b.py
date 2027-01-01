from direzione import *
import sys

def compare(y,hi,v,old,fresh,g,vol,beta):
    valid=(~v|np.isfinite(y)).all(1)
    group=hi&valid[:,None]&np.isfinite(old+fresh+g+vol+beta)
    a=corr(g,y,group,3);b=corr(fresh,y,group,3);c=corr(old,y,group,3)
    ok=np.isfinite(a+b+c)
    sel=np.flatnonzero(ok&(group.sum(1)>=8))
    part=np.full(len(y),np.nan)
    if len(sel):
        w=group[sel]
        def norm(x):
            u=rank(x[sel],w)
            return np.where(w,(u-(w.sum(1)[:,None]+1)/2)/w.sum(1)[:,None],0)
        x=np.stack((w.astype(float),norm(fresh),norm(vol),norm(beta)),axis=2)
        z=np.stack((norm(g),norm(y)),axis=2)
        good=np.linalg.matrix_rank(x)==4
        res=z-x@(np.linalg.pinv(x)@z)
        n=np.linalg.norm(res,axis=1)
        good&=(n.min(1)>1.e-10)
        num=(res[:,:,0]*res[:,:,1]).sum(1)
        part[sel[good]]=num[good]/n[good].prod(1)
    return pd.DataFrame(dict(continuita=a,aggiornato=b,mensile=c,delta=a-b,calendario=b-c,parziale=part,ampiezza=group.sum(1))).where(pd.Series(ok),axis=0),group
def simulate(i):
    rng=np.random.default_rng(20270101+i)
    n,N=1350,50
    r=rng.normal(0,.01,(n,N))
    c=np.cumprod(1+r,axis=0)
    days=np.arange(798,n);s=days//21*21
    vol=score(r).rolling(126).std().to_numpy()[s]
    beta=score(r).rolling(126).corr(pd.Series(rng.normal(size=n))).to_numpy()[s]
    anno=ratio(c[s-21],c[s-252]);lungo=ratio(c[s-21],c[s-777])
    full=np.ones_like(anno,bool)
    x=features(*[(2*pct(u,full)-1).ravel() for u in (vol,beta,anno,lungo)])
    g=score(np.sign(r)).shift(21).rolling(231).mean().to_numpy()[days]
    fresh=ratio(c[days-21],c[days-252])
    lc=[fresh,g,anno];f=anno
    out=[]
    for h in (5,21):
        y=ratio(sposta(c,-1-h)[days],sposta(c,-1)[days])
        lab=labels(y,np.isfinite(y))
        t=np.arange(len(days)).repeat(N)
        pred,_=predict(x,lab.reshape(-1,3),t,np.arange(0,len(days),21),h,True,i==0)
        q=pred.reshape(len(days),N,3)
        v,hi,d=prepara(q[:,:,1],q[:,:,0],anno,lungo,lc,f)
        z,group=compare(y,hi,v,anno,fresh,g,vol,beta)
        ids=np.flatnonzero(z.delta.notna())
        ret=(pnl(g,y,group)-pnl(fresh,y,group))[ids[0]::h]
        out.append(dict(i=i,H=h,delta=z.delta.mean(),parziale=z.parziale.mean(),
            media=np.nanmean(ret),q=np.nanmean(ret**2)))
    return out

if __name__=='__main__':
    if len(sys.argv)>1:
        j=int(sys.argv[1])
        pd.DataFrame([row for i in range(j,128,4) for row in simulate(i)]).to_csv(Q6/f'bnull{j}.csv',index=False)
    else:
        z=pd.concat([pd.read_csv(Q6/f'bnull{j}.csv') for j in range(4)])
        rows=[]
        for h,a in z.groupby('H'):
            assert a.i.nunique()==len(a)==128 and np.isfinite(a).all().all()
            for name,val in [('delta',a.delta),('parziale',a.parziale),('Sharpe',a.media*np.sqrt(252/h/a.q.mean()))]:
                t=val.mean()*np.sqrt(len(val))/val.std(ddof=1)
                rows.append(dict(H=h,misura=name,rep=len(val),media=val.mean(),t=t,p=2*student.sf(abs(t),len(val)-1)))
        a=pd.DataFrame(rows).sort_values('p')
        a['Holm']=np.minimum(1,np.maximum.accumulate(a.p.to_numpy()*np.arange(len(a),0,-1)))
        print(a)
        save6(a,'rumore_b')
        assert a.Holm.min()>.05
        (P6/'nullb.ok').write_text('ok')
