"""W36B. La funzione calibra legge solo esiti maturi, valuta separatamente le nuove previsioni."""
from conto36 import *
nuove=['INTERVALLO','RECUPERO','CORRETTA','SENZA_REC','TUTTO_B']
def loss(y,x):
    e=y[:,None]-x;return np.maximum(e*tau[:3],e*(tau[:3]-1)).mean(1)
def calibra(z,a,w,L,ap,end,full):
    ix=a['ix'];N=len(ix);mo=z['mo'];mo=mo[mo<=end];k=np.flatnonzero(z['keep'])
    ids=z['BP_ids'][ix].clip(0,ap.shape[1]-1)
    valid=(w[ix]>0)&np.isfinite(a['pred'][:,0,:,0])
    weak=(a['aux'][:,:,0]<=np.log(.97))&valid
    week=pd.DatetimeIndex(z['dates'][:end]).isocalendar().week.to_numpy(int)
    ws=np.flatnonzero(np.r_[True,np.diff(week)!=0])
    factors=np.ones((N,4));prob=np.full((N,4),np.nan);cond=prob.copy()
    pick=np.zeros((N,4,2),bool);log=[];scores=[]
    for h,horizon in enumerate(H):
        raw=a['quant'][:,:,3*h:3*h+3]
        rec=a['pred'][:,:2,:,8+h].mean(1).clip(0,1)
        def widen(arr,mul):
            mid=arr[...,1:2];return mid+(arr-mid)*mul
        def obs(t,jj):
            origin=L[t+58,jj]
            block=L[t+64:t+64+horizon,jj]
            return np.where(np.isfinite(block).all(0),(np.max(block,0)>=origin),np.nan)
        i=0;j=0;lst=[];rr=[];bc=[];err=[];berr=[];used=0
        for start,finish in zip(mo,mo[1:]):
            while i<N and ix[i]+horizon+5<=start:
                t=ix[i];id0=ids[i];y=ap[t+horizon,id0]/ap[t,id0]-1
                good=valid[i]&np.isfinite(y)
                if good.any():
                    val=y[good];l=raw[i,good];d=val-l[:,1];width=np.where(d>0,l[:,2]-l[:,1],l[:,1]-l[:,0])
                    samples=np.abs(d)/np.maximum(.001,width)
                    lst.extend(np.repeat(samples,2//len(val)).tolist())
                    if factors[i,h]!=1 or pick[i,h,0]:
                        err.append((loss(val,widen(l,factors[i,h]))-loss(val,l)).mean())
                if weak[i].any():
                    target=obs(t,id0)
                    ok=weak[i]&np.isfinite(target)
                    if ok.any():
                        rr.append(target[ok].mean())
                        if np.isfinite(prob[i,h]):
                            berr.append(np.mean((prob[i,h]-target[ok])**2-(rec[i,ok]-target[ok])**2))
                i+=1
            while j<len(ws) and ws[j]+horizon+5<=start:
                t=ws[j];j+=1
                fl=L[t+63,k]-L[t+58,k]<=np.log(.97)
                if fl.any():
                    ob=obs(t,k[fl])
                    if np.isfinite(ob).any():bc.append(np.nanmean(ob))
            at=(ix>=start)&(ix<finish)
            if len(lst)>=52:
                factors[at,h]=np.clip(np.quantile(lst,.80),.5,3)
                pick[at,h,0]=len(err)<13 or np.mean(err[-52:])<0
            if len(rr)>=26 and len(bc)>=26:
                prob[at,h]=np.mean(rr);cond[at,h]=np.mean(bc)
                pick[at,h,1]=len(berr)<13 or np.mean(berr[-52:])<0
            last=max(ix[i-1] if i>0 else -100,ws[j-1] if j>0 else -100)+horizon
            assert last+5<=start
            log.append([horizon,start,last,len(lst)//2,len(rr),min(52,len(err)),min(52,len(berr))])
        if full:
            t,c=np.where(valid&((ix[:,None]+horizon)<=end));jj=ids[t,c]
            y=ap[ix[t]+horizon,jj]/ap[ix[t],jj]-1
            r0=raw[t,c];r1=widen(r0,factors[t,h,None]);r2=np.where(pick[t,h,0,None],r1,r0)
            output=[horizon,int(np.isfinite(y).sum()),pick[:,h,0].sum(),pick[:,h,1].sum()]
            for r in [r0,r1,r2]:
                ok=np.isfinite(y)
                output.extend([np.mean((y[ok]>=r[ok,0])&(y[ok]<=r[ok,2])),np.nanmean(loss(y,r)),np.mean(r[ok,2]-r[ok,0])])
            f=weak[t,c]&np.isfinite(prob[t,h])
            path=L[ix[t[f],None]+64+np.arange(horizon),jj[f,None]]
            target=(np.max(path,1)>=L[ix[t[f]]+58,jj[f]]).astype(float);ok=np.isfinite(path).all(1)
            rawp=rec[t[f],c[f]];cal=prob[t[f],h]
            output.append(ok.sum())
            for yhat in [rawp,cal,np.where(pick[t[f],h,1],cal,rawp),cond[t[f],h]]:
                output.append(np.mean((target[ok]-yhat[ok])**2))
            scores.append(output)
    return dict(mul=factors,prob=prob,cond=cond,pick=pick,log=np.array(log)),scores
def plans(rel,a,cor,end):
    v=a['pred'].copy();q=a['quant'].copy()
    for i in range(4):
        r=q[:,:,3*i:3*i+3];mid=r[:,:,1:2]
        r[:]=mid+(r-mid)*np.where(cor['pick'][:,i,0],cor['mul'][:,i],1.)[:,None,None]
        mask=cor['pick'][:,i,1]
        v[mask,:2,:,8+i]=cor['prob'][mask,i,None,None];v[mask,2,:,8+i]=cor['cond'][mask,i,None]
    def mk(y,x):return modelli(rel,dict(a,pred=y,quant=x),end)[0]
    v0=a['pred'].copy();v0[:,:,:,9]=0
    cq=mk(a['pred'],q);cr=mk(v,a['quant']);both=mk(v,q);zero=mk(v0,a['quant'])
    return [cq['MEDIA_D'],cr['MEDIA_D'],both['MEDIA_D'],zero['MEDIA_D'],both['INSIEME']]
def single(job):
    g,m=job;z,a,b,ac,mc,cv,cf=setup(g,m)
    end=z['mo'][-1];days=pd.DatetimeIndex(z['dates']);L,ap=bank[m];rel=b['RELATIVA']
    corr,scores=calibra(z,a,rel[1],L,ap,end,True)
    p=plans(rel,a,corr,end)
    cut=z['mo'][45];mask=a['ix']<cut
    sub={k:y[mask] for k,y in a.items()}
    co,_=calibra(z,sub,rel[1][:cut],L[:cut+63],ap[:cut],cut,False)
    for k in co:
        if k!='log':np.testing.assert_equal(corr[k][mask],co[k])
    sp=plans(tuple(r[:cut+1] for r in rel),sub,co,cut)
    for u,v in zip(p,sp):np.testing.assert_equal(u[1][:cut],v[1][:cut])
    data=[];res=dict(**corr,pesi=np.stack([x[1][:-1] for x in p]))
    for j,s in enumerate(scenes):
        vv=[]
        for i,k in enumerate(nuove):
            pl=p[i];v,f,lim,err=run(m,k,pl,end,s);assert z['keep'][f['id']].all()
            vv.append(v)
            data.append(record(m,g,k,s,f,v,lim,exposure(m,v,f),days))
            if j==3 and i in (2,4):
                sv,sf,*_=run(m,k,pl,cut,s)
                np.testing.assert_equal(v[:cut+1],sv);np.testing.assert_equal(f[f['day']<cut],sf)
        res['v'+str(j)]=np.stack(vv)
    np.savez_compressed(Q/f'cal_{g}_{m}.npz',**res)
    print(g,m,flush=True)
    return data,[[m,g]+x for x in scores]
if __name__=='__main__':
    old.mot.mot.s.setup_market()
    bank={m:prev.loadmarket(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        a,b=zip(*pool.map(single,[(g,m) for g in gruppi for m in aree],chunksize=1))
    u=pd.DataFrame(sum(a,[]))
    u.to_csv(Q/'universiB.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    salva('calibrazione',sum(b,[]),'area gruppo h casi date_q date_p cop0 pin0 width0 cop1 pin1 width1 cop2 pin2 width2 deboli br0 br1 br2 br_catalogo'.split())
    salva('cataloghiB',u[u.gruppo=='FULL'].drop(columns=['impronta']))
    ref=pd.read_csv(Q/'universi.csv.gz')
    rows=[]
    for k in nuove:
        for ctrl in ['BP','RELATIVA','INSIEME' if k=='TUTTO_B' else 'MEDIA_D']:
            for m in aree:
                for s in scenes:
                    x=u.query("area==@m and metodo==@k and scenario==@s").set_index("gruppo")
                    y=ref.query("area==@m and metodo==@ctrl and scenario==@s").set_index("gruppo")
                    cols=['CAGR','maxDD','Calmar','Sortino']
                    w=x[cols]-y[cols];v=w.drop(index="FULL")
                    rows.append([m,s,k,ctrl,*w.loc['FULL'],*v.median(),((v.Calmar>1.e-9)&(v.Sortino>1.e-9)).sum(),((v.Calmar< -1.e-9)&(v.Sortino< -1.e-9)).sum()])
    salva('panieriB',rows,'area scenario metodo base CAGR maxDD Calmar Sortino med_CAGR med_maxDD med_Calmar med_Sortino entrambi peggio'.split())
