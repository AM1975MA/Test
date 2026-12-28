"""Stime dirette sul valore aggiunto in punti base di patrimonio. Nessun campo futuro nelle X."""
from effetti import *
stimatori=['TEORIA','FISSA100','DIRETTA','MEDIA','ZERO']
def input_x(a,weights):
    L,N,M=a['pred'].transpose(1,0,2,3);v=(L+N)*.5
    R=a['rho'];q=a['quant'];u=a['aux'];d=R[:,0,None]+np.zeros_like(weights)
    pred=np.stack([-.25*(v[:,:,1]+.003)-2/4750,v[:,:,12],v[:,:,13]],axis=-1)*(.95*10000*weights[...,None])
    x=np.stack([v[:,:,1],v[:,:,5],v[:,:,9].clip(0,1),v[:,:,0],v[:,:,3],q[:,:,3],q[:,:,5]-q[:,:,3],
               np.abs(L[:,:,1]-N[:,:,1]),np.nan_to_num(u[:,:,0]),d,weights,np.log1p(np.nan_to_num(u[:,:,1]).clip(0)/4750)],axis=-1)
    ok=(weights>0)&np.isfinite(L[:,:,0])
    assert np.isfinite(x[ok]).all() and np.isfinite(pred[ok]).all()
    return x,ok,pred
def work(X,ok,theory,ix,mo,Y):
    # modelli candidati 10, 100, 1000, media delle date, nullo
    n=len(ix);fore=np.full((n,2,5,3),np.nan);sel=fore.copy()
    th=np.full((n,5),np.nan);log=[]
    loss=np.full((n,5),np.nan);err=loss.copy()
    next_i=0;dates=[];mature=[]
    for start,finish in zip(mo[:-1],mo[1:]):
        while next_i<n and ix[next_i]+13<=start:
            i=next_i;next_i+=1
            keep=ok[i]
            if not keep.any():continue
            y=Y[i,keep]
            assert np.isfinite(y).all()
            dates.append(i)
            if np.isfinite(fore[i,keep,0,1]).all():
                loss[i]=((fore[i,keep,:,1]-y[:,None,1])**2).mean(0)
                err[i]=np.abs(sel[i,keep,:,1]-y[:,None,1]).mean(0)
                mature.append(i)
        if len(dates)<26:continue
        samples=np.array(dates)
        ri,ci=np.nonzero(ok[samples]);ids=samples[ri]
        x=X[ids,ci];y=Y[ids,ci]
        wgt=1/ok[ids].sum(1,keepdims=True)
        assert ix[ids.max()]+13<=start and np.isfinite(y).all()
        mu=(x*wgt).sum(0)/len(dates);scale=np.sqrt(((x-mu)**2*wgt).sum(0)/len(dates))
        scale=np.where(scale<1.e-9,1.,scale)
        x=(x-mu)/scale
        mean=(y*wgt).sum(0)/len(dates)
        mat=x.T@(wgt*x)
        target=x.T@((y-mean)*wgt)
        co=np.stack([np.linalg.solve(mat+k*np.eye(mat.shape[0]),target) for k in (10,100,1000)])
        valid=mature[-52:];score=loss[valid].mean(0) if len(valid)>=13 else np.full(5,np.nan)
        pick=int(np.argmin(score)) if len(valid)>=13 else 1
        risk=err[valid].mean(0) if len(valid)>=13 else np.zeros(5)
        at=(ix>=start)&(ix<finish)
        rr,cc=np.nonzero(ok & at[:,None])
        xx=((X[rr,cc]-mu)/scale).clip(-5,5)
        data=np.zeros((len(rr),5,3))
        data[:,:3]=np.einsum('ij,bjk->ibk',xx,co)+mean
        data[:,3]=mean
        fore[rr,cc]=data
        sel[rr,cc,0]=theory[rr,cc]
        sel[rr,cc,1:]=data[:,[1,pick,3,4]]
        th[at]=5+.1*risk
        log.append([start,ix[ids.max()]+8,len(dates),len(valid),pick,*risk,*score])
    return sel,th,np.array(log)
def previsione(g,m):
    z,a,b,stop=carica(g,m);ix=a['ix'];mo=z['mo'];end=mo[-1]
    with np.load(Q/f'effetti_{g}_{m}.npz') as ar:
        Y=ar['y'];np.testing.assert_equal(ix,ar['ix']);np.testing.assert_equal(contesti,ar['contesti'])
    cut=mo[48];n=np.sum(ix<cut)
    predictions=[];thresholds=[];logs=[];stats=[];records=[]
    # Prime 48 mensilità ripetute con input troncati e senza risultati successivi.
    for j,ctx in enumerate(contesti):
        x,ok,teo=input_x(a,b[ctx[0]][1][ix])
        y=Y[j]
        pred,th,log=work(x,ok,teo,ix,mo,y)
        yy=y[:n].copy();yy[ix[:n]+8>=cut]=np.nan
        sub={k:v[:n] for k,v in a.items()}
        xx,subok,tt=input_x(sub,b[ctx[0]][1][ix[:n]])
        pre2,th2,log2=work(xx,subok,tt,ix[:n],mo[:49],yy)
        for u,v in [(pred[:n],pre2),(th[:n],th2),(log[:len(log2)],log2)]:np.testing.assert_equal(u,v)
        assert (log[:,0]-log[:,1]>=5).all()
        predictions.append(pred);thresholds.append(th);logs.append(log)
        stats.append([m,g,j,len(log),int(np.min(log[:,0]-log[:,1])),int((log[:,3]>=13).sum()),*np.bincount(log[:,4].astype(int),minlength=5)])
        if j==8: # RELATIVA, stop ordinario, parziali
            with np.load(Q/f'effetti_{g}_{m}.npz') as ar:aux=ar['aux'][j]
            common=np.isfinite(pred[:,:,0,1])&np.isfinite(y[:,:,1])
            for i,k in enumerate(stimatori):
                h=pred[:,:,i,1];tgt=y[:,:,1]
                err=(h-tgt)[common];win=(tgt>1.e-8)
                for rule,barrier in [('zero',0),('fissa',5),('dinamica',th[:,i,None])]:
                    keep=common&(h>barrier)
                    skip=common&~keep
                    def av(arr,mask):return arr[mask].mean() if mask.any() else np.nan
                    records.append([m,g,k,rule,int(common.sum()),int((common&win).sum()),np.mean(err**2),np.mean(abs(err)),np.mean(err),
                        int(keep.sum()),int((keep&win).sum()),int((keep&(tgt< -1.e-8)).sum()),int((skip&win).sum()),
                        av(h,keep),av(tgt,keep),av(tgt,skip),av(aux[:,:,0],keep),av(aux[:,:,1],keep),av(aux[:,:,2],keep),
                        np.where(keep,tgt,0).sum()/common.sum(),int((keep&(np.abs(tgt)<1.e-8)).sum())])
    ln=np.array([len(l) for l in logs])
    np.savez_compressed(Q/f'prev_{g}_{m}.npz',ix=ix,prev=predictions,bar=thresholds,log=np.concatenate(logs),idx=np.r_[0,ln.cumsum()])
    print(g,m,len(stats),len(records),flush=True)
    return stats,records
def task(pair):return previsione(*pair)
if __name__=='__main__':
    a,b=zip(*batch(task))
    if not sys.argv[1:]:
        salva('stima',sum(a,[]),'area gruppo contesto mesi minimo selezioni k10 k100 k1000 media zero'.split())
        frame=pd.DataFrame(sum(b,[]),columns='area gruppo stimatore soglia casi positivi mse mae bias tagli favorevoli dannosi persi prev_pb ottenuto_pb rifiuti_pb extracosti_pb ordini limite_pb per_caso_pb nulli'.split())
        frame.to_csv(Q/'previsioni.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        for m in aree:salva('previsioni_'+m,frame[frame.area==m])
