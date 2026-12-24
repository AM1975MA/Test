"""L04P7-E. Diagnostic only. Fixed architecture and rate at each date, no outer selection."""
from select7 import *
check('data','paths','tree','locked')
rows=[];details=[];policies=[];bands=[];inner=[]
for m in areas:
    q=Walk(m);a=dict(np.load('priv7/out_'+m+'.npz'))
    r=dict(np.load('priv2/'+m+'.npz'));prev=np.load('priv4/'+m+'.npz')['prev']
    y=np.load('priv3/y'+m+'.npy');u=np.sign(y);ex=abs(y)>=.03
    sel=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec')))!=0
    S=a['calls'][:,0];gate=a['gate']
    cc=pd.read_csv('p7/choices_'+m+'.csv').query("model=='Net'").set_index('j')
    z=q.j>=21;ix=q.row[z];months=q.j[z]-21;N=len(ix)
    assert np.array_equal(ix,np.flatnonzero(a['s']))
    files=[dict(np.load(f'priv7/epoch_{m}_{seed}.npz')) for seed in [147]+list(range(900,912))]
    P=np.stack([f['P'][z] for f in files],axis=1)
    fit=np.stack([f['train'][21:] for f in files],axis=1)
    np.testing.assert_allclose(P[np.arange(N),0,cc.epochs.to_numpy()[months]],a['prob'][ix,0],atol=1e-12,rtol=0)
    F=a['prob'][ix,5];Y=(y[ix]*q.s[z]<0).astype(float)
    ref=pd.read_csv('p7/initial.csv').query('m==@m').set_index('scope')
    for scope,mask in [('all',ex[ix]),('A2gate',ex[ix]&sel[ix]&gate[ix])]:
        t=months[mask];yy=Y[mask];pp=P[mask];ff=F[mask];dates=np.unique(t)
        err=(pp-yy[:,None,None])**2
        daily=np.full((34,13,25),np.nan);fday=np.full(34,np.nan)
        for k in dates:
            daily[k]=err[t==k].mean(0);fday[k]=np.mean((ff[t==k]-yy[t==k])**2)
        b=np.nanmean(daily,0);freq=np.nanmean(fday)
        for key,x in [('initial',b[0,0]),('final24',b[0,-1]),('freq',freq),('before12',b[1:,0].mean())]:
            np.testing.assert_allclose(x,ref.loc[scope,key],rtol=0,atol=1e-9)
        for e in range(25):
            orig=daily[dates,0,e];other=b[1:,e]
            rows.append(dict(m=m,scope=scope,epoch=e,n=len(t),dates=len(dates),fit=np.nanmean(fit[:,0,e]),
                brier=b[0,e],vs0=b[0,e]-b[0,0],freq=freq,vsFreq=b[0,e]-freq,better_dates=int(sum(orig<daily[dates,0,0])),
                avg12=other.mean(),delta12=other.mean()-b[1:,0].mean(),better0=int(sum(other<b[1:,0])),
                betterFreq=int(sum(other<freq)),pooled24=np.mean([np.mean((pp[t==d,1:,e].mean(1)-yy[t==d])**2) for d in dates]),
                mean_abs_move=np.mean([np.mean(abs(pp[t==d,0,e]-pp[t==d,0,0])) for d in dates])))
        for k in dates:
            for e in (0,1,2,4,8,12,16,24):
                details.append(dict(m=m,scope=scope,date=q.dates[k+21],epoch=e,n=sum(t==k),brier=daily[k,0,e],freq=fday[k],mean12=daily[k,1:,e].mean()))
        for L in (3,6):
            rng=np.random.default_rng(7447+L)
            starts=rng.integers(0,34,size=(10000,(34+L-1)//L));idx=((starts[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
            for label,series in [('orig',daily[:,0]),('avg12',daily[:,1:].mean(1))]:
                for e,h in [(1,0),(24,0),(24,1),(1,-1),(24,-1)]:
                    diff=series[:,e]-(series[:,h] if h>=0 else fday)
                    boot=diff[idx];cnt=np.isfinite(boot).sum(1)
                    draws=np.nansum(boot,1)[cnt>0]/cnt[cnt>0]
                    lo,hi=np.quantile(draws,[.005,.995])
                    bands.append(dict(m=m,scope=scope,L=L,series=label,epoch=e,vs=h,estimate=np.nanmean(diff),lo=lo,hi=hi,undefined=sum(cnt==0)))
    # Rebuild prequential epoch zero for the locked seeds for all required architectures.
    raw={}
    for name in cc.choice.unique():
        obj=np.load('priv7/'+m+'_'+name+'.npz')['pred']
        raw[name]=np.concatenate([np.full((len(q.j),2,1),np.nan),obj],axis=2)
    limits=np.zeros((34,25));best0=np.zeros(34,int)
    for j in range(10,55):
        tr,te,x,b,yt,w=q.advance(j)
        if len(te):
            for name in raw:
                B=design(b,name)
                raw[name][te,:,0]=np.mean([forward(init(name,s),B,name)[0] for s in seeds],axis=0)[:,None]
        if j<21:continue
        row=cc.loc[j];pred=raw[row.choice][:,lrs.index(row.lr)]
        va=tr[q.j[tr]>=10];ty=q.j[va];v=1/np.bincount(ty)[ty];v/=v.sum()
        loss=v@((pred[va]-q.y[va,None])**2)
        e0=stop(loss)[0];best0[j-21]=e0
        assert stop(loss[1:])[0]+1==row.epochs
        limits[j-21]=[threshold(col,q.y[va]) for col in pred[va].T]
        assert limits[j-21,row.epochs]==row.threshold
        inner.append(dict(m=m,date=q.dates[j],arch=row.choice,lr=row.lr,original=row.epochs,allow0=e0,
            v0=loss[0],v1=loss[1],v24=loss[24],best=loss[e0],n=len(va)))
    both=sel&ex&(prev>=0)&sel[prev]&ex[prev];b=np.flatnonzero(both);p=prev[b];stable=u[b]==u[p]
    base=(~stable)&(S[b]==u[b])&(S[p]==u[p])
    for name,ep in [(str(e),np.full(34,e)) for e in range(25)]+[('allow0',best0),('original',cc.epochs.to_numpy())]:
        pred=P[np.arange(N),0,ep[months]]
        action=gate[ix]&(pred<limits[months,ep[months]])
        signal=S.copy();signal[ix[action]]=a['s'][ix[action]]
        if name=='original':np.testing.assert_array_equal(signal,a['calls'][:,2])
        right=signal[b]==u[b];old=signal[p]==u[p];exact=(~stable)&right&old
        def score(take):
            t=months[take];v=1/np.bincount(t)[t];return np.average((pred[take]-Y[take])**2,weights=v)
        policies.append(dict(m=m,epoch=name,zero_choices=sum(ep==0),all_brier=score(ex[ix]),gate_brier=score(ex[ix]&sel[ix]&gate[ix]),
          changes=sum((S!=signal)&sel),false=sum(stable&(signal[b]!=signal[p])),harm=sum(stable&old&~right),
          exact=sum(exact),lost=sum(base&~exact),new=sum(~base&exact),min_gate=min(pred[sel[ix]&gate[ix]])))
for name,T in [('epochs',rows),('epoch_bands',bands),('epoch_decisions',policies),('epoch_inner',inner),('epoch_monthly',details)]:
    save(T,'p7/'+name)
print('EPOCH_CHECKS_OK')
