from base import *
from mix import reg,hurdle,normed
import multiprocessing as mp,os,time
from scipy.special import softmax
L=np.logspace(-4,1,6)
def read(m,g):
    with np.load(P/'panel'/f'{key(m,g)}.npz') as u:
        data=dict(u)
    weeks=data.pop('weeks');n=int(data.pop('nmonths'))
    a=[{} for _ in range(n)]
    for name,value in data.items():
        h,k=name.split('_');a[int(h)][k]=value.item() if value.ndim==0 else value
    return weeks,[v for v in a if v['n']>=2]
def basis(v):
    x=v['X'];y=v['y'];n=len(y)
    return x.T@x/n,x.T@y/n,y@y/n
def train(A,B,w):
    w=w/w.sum()
    return np.linalg.solve((w@A.reshape(len(A),-1)).reshape(1,A.shape[1],-1)+L[:,None,None]*np.eye(A.shape[1]),np.broadcast_to((w@B)[None,:,None],(len(L),B.shape[1],1)))[:,:,0]
def choose(j,sc):
    return np.lexsort((j,-sc))[:2]
def predict(m,g,d,weeks,a,truncate=0):
    # La validazione interna salva le perdite dei modelli emessi in precedenza.
    # Per selezionare la penalità usa solo validation con data di chiusura già trascorsa.
    A,B,C=[np.array(z) for z in zip(*[basis(v) for v in a])]
    states=np.stack([v['state'] for v in a])
    exitdays=np.array([v['b'] for v in a]);entrydays=np.array([v['t'] for v in a])
    err=np.full((len(a),2,len(L)),np.nan)
    results=[];pred={};pars=[];full=[]
    for h,v in enumerate(a):
        t=v['t'];ii=np.flatnonzero(exitdays<=t);n=len(ii)
        if n<4:continue
        assert ii.max()<h and exitdays[ii].max()<=t
        prev=weeks[weeks[:,0]<t,1:]
        pr,centers,bic,dur,stay=reg(prev,states[np.r_[ii,h]])
        p=pr[-1];past=pr[:-1];overlap=past@p
        weights=[1+overlap,np.ones(n)]
        losses=err[ii];known=np.isfinite(losses).all((1,2))
        lam=np.argmin(losses[known].sum(0),axis=1) if known.any() else np.ones(2,dtype=int)*(len(L)-1)
        models=[train(A[ii],B[ii],q) for q in weights]
        beta=np.array([f[k] for f,k in zip(models,lam)])
        X=v['X'];scores=X@beta.T
        # L'esito corrente non entra nel calcolo delle stime né della penalità odierna
        if d[t+1].year>=2022:
            tag=dict(area=m,gruppo=g,mese=d[t+1].strftime('%Y-%m'))
            hist=[a[i]['r'] for i in ii]
            norm=[r/states[j,2] for r,j in zip(hist,ii)]
            cut,levels,bics,dist=hurdle(np.concatenate(norm),n)
            lim=cut*v['state'][2]
            history=np.array([[np.median(r),np.sort(r)[-2:].mean(),(r/q>cut).mean() if np.isfinite(cut) else np.nan,float(np.median(r)>0)] for r,q in zip(hist,states[ii,2])])
            # Media nel regime, mescolata con il posteriore di vigilia
            wp=(past/np.maximum(past.sum(0),1e-14))@p
            wp=wp/wp.sum() if wp.sum()>1.e-12 else np.ones(n)/n
            est=wp@history;naive=history.mean(0)
            meta=dict(**tag,chiusura=d[t].date(),ultima_uscita=d[int(exitdays[ii].max())].date(),n_storia=n,n_validazione=int(known.sum()),n_sett=len(prev),n=len(X),
                K=len(p),stato=p.argmax()+1,conf=p.max(),durata=dur,persistenza=stay,k_soglia=levels,soglia=lim,soglia_norm=cut,vol=v['state'][2],lam=L[lam[0]],lam_senza=L[lam[1]],
                stima_med=est[0],base_med=naive[0],stima_max=est[1],base_max=naive[1],stima_quota=est[2],base_quota=naive[2],stima_pos=est[3],base_pos=naive[3])
            # Controllo di identità riproducibile, non allena nessun parametro.
            shift=1+(h*37)%(len(X)-1);vec=dict(R=scores[:,0],S=scores[:,1],M=X[:,2],P=np.roll(scores[:,0],shift))
            pred[h]=dict(ids=v['j'],score=scores,beta=beta,prob=p,centers=centers,bic=np.array(bic),bic_soglia=np.array(bics),soglia=lim,
                       estimates=est,naive=naive,losses=losses[known].sum(0))
            if len(dist):
                for k,ar in zip(['centri_soglia','p_soglia','var_soglia'],dist):pred[h][k]=np.array(ar)
            for k,sc in vec.items():pred[h][k]=v['j'][choose(v['j'],sc)]
            if not truncate:
                r=v['r'];inc=(r>lim) if np.isfinite(lim) else None
                ix=np.argsort(r)[-2:];oracle=r[ix].mean();mean=r.mean()
                complete=v['entered']&v['ok']
                def avg(x):return x.mean() if len(x) else np.nan
                z=dict(**meta,mediana=np.median(r),media=mean,top=oracle,quota=inc.mean() if inc is not None else np.nan,positiva=int(np.median(r)>0),acquistati=v['entered'].sum(),incompleti=(~v['ok']).sum(),eseguiti=complete.sum(),
                    media_ok=avg(r[complete]),top_ok=np.sort(r[complete])[-2:].mean() if complete.sum()>=2 else np.nan)
                for k,sc in vec.items():
                    pair=choose(v['j'],sc);rx=rank(sc);ry=v['y'];u=rx@rx*(ry@ry)
                    z[k]=r[pair].mean();z[k+'_ic']=rx@ry/np.sqrt(u) if u>0 else np.nan
                    z[k+'_success']=inc[pair].mean() if inc is not None else np.nan
                    z[k+'_percentile']=(ry[pair]+.5).mean()
                    z[k+'_ok']=z[k] if complete[pair].all() else np.nan
                    z[k+'_identici']=len(set(pair)&set(ix))
                results.append(z)
                for k,u in enumerate(p):
                    pars.append(dict(**tag,stato=k+1,p=u,med5=100*np.expm1(centers[k,0]),disp5=100*centers[k,1],vol21=centers[k,2],corr=centers[k,3]))
                if g=='FULL':
                    for k,u in enumerate(bic):full.append(dict(**tag,modello='regimi',k=k+1,bic=u))
                    for k,u in enumerate(bics):full.append(dict(**tag,modello='soglia',k=k+1,bic=u))
        for b,coef in enumerate(models):
            err[h,b]=(coef@A[h]*coef).sum(1)-2*(coef@B[h])+C[h]
    return pred,results,pars,full
def calc(task):
    m,g=task
    wk,a=read(m,g)
    with np.load(f'data/sim8/{m}_mercato.npz') as e:d=pd.DatetimeIndex(e['days'])
    pred,rows,pars,full=predict(m,g,d,wk,a)
    assert len(rows)==58
    checks=[]
    for h in ([list(pred)[k] for k in [0,11,23,35,47]] if g=='FULL' else [list(pred)[35]]):
        t=a[h]['t'];small=a[:h+1]
        # Corrompere deliberatamente tutte le uscite non mature per il prefisso.
        s=[{**v,'r':np.full(v['n'],777.),'y':np.full(v['n'],12.)} if v['b']>t else v for v in small]
        other=predict(m,g,d,wk[wk[:,0]<=t],s,True)[0]
        for k in pred[h]:np.testing.assert_allclose(other[h][k],pred[h][k],rtol=0,atol=1.e-11,equal_nan=True)
        checks.append(dict(area=m,gruppo=g,mese=d[t+1].strftime('%Y-%m'),campi=len(pred[h]),scarti=0))
    dic={f'{a[h]["t"]}_{k}':v for h,x in pred.items() for k,v in x.items()}
    np.savez_compressed(P/'previsioni'/f'{key(m,g)}.npz',**dic)
    return rows,pars,full,checks
if __name__=='__main__':
    (P/'previsioni').mkdir(exist_ok=True)
    jobs=[(m,g) for g in G for m in AREAS];out=[[],[],[],[]]
    if len(sys.argv)>1:jobs=jobs[:3]
    start=time.time()
    with mp.get_context('fork').Pool(int(os.getenv('OP2_WORKERS','6'))) as pool:
        for i,s in enumerate(pool.imap(calc,jobs)):
            for o,a in zip(out,s):o.extend(a)
            if i%10==0:print(i+1,round(time.time()-start,1),flush=True)
    pd.DataFrame(out[0]).to_parquet(P/'esiti.parquet',index=False)
    pd.DataFrame(out[1]).to_parquet(P/'centri.parquet',index=False)
    save([x for x in out[0] if x['gruppo']=='FULL'],'mensili')
    save([x for x in out[1] if x['gruppo']=='FULL'],'centri')
    save(out[2],'criteri');save(out[3],'prefissi')
