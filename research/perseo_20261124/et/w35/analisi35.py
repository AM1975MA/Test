"""Solo diagnosi. Non caricato dal simulatore."""
from insieme35 import *
from stima35 import prev,conto,cost,H,netto
def auc(y,score):
    n=y.sum();d=len(y)-n
    if n==0 or d==0:return np.nan
    return (pd.Series(score).rank().values[y==1].sum()-.5*n*(n+1))/(n*d)
def run(m,groups):
    L,ap=prev.loadmarket(m)
    _,_,pc,_,_,med,_=conto.griglia(m,m=='TR')
    qq=[];aa=[];zz=[];dd=[];ww=[]
    for g in groups:
        with np.load(q/f'run_{g}_{m}.npz') as ar:
            mo=ar['mo'];end=mo[-1];dates=pd.DatetimeIndex(ar['dates']);ids=ar['ids'];weights=ar['pesi']
            v=ar['v0'];late=ar['v1'][ar['r1']];code=ar['azioni'];choices=ar['choice'];last=ar['last'];U=ar['U'];veto=ar['veto']
        with np.load(prev.q/f'seg_{g}_{m}.npz') as ar:keep=ar['keep']
        with np.load(q/f'stime_{g}_{m}.npz') as ar:
            ix=ar['ix'];f=ar['f'];bench=ar['null'];cand=ar['cand'];val=ar['value'];weak=ar['caduta']
            for i in range(13):
                tr=ar['tr'+str(i)]
                assert np.all(tr[:,0]-tr[:,2]>=5) and np.all(tr[:,1]>=26) and np.all(tr[:,3]<=52)
                assert np.all(tr[tr[:,3]>=13,4]==np.argmin(tr[tr[:,3]>=13,5:],1))
        rd=np.flatnonzero(cand>=0)
        ci=cand[rd]
        assert keep[ci].all() and (ids[1,ix[rd]]!=ci[:,None]).all()
        assert (med[ix[rd],ci]*pc[ix[rd],ci]>=47500).all() and (pc[ix[rd],ci]<=4750).all()
        # Verifica indipendente delle 2 scelte mensili con ranghi di pandas.
        idx=[nomi.index(k) for k in rosa];n=0
        for j,t in enumerate(last):
            if t<0:assert (choices[j]==1).all();continue
            assert t==mo[j-1] and mo[j]-t>=18
            a=mo[max(j-37,0)]
            rk=[]
            for path in [v,late]:
                s=path[idx,a:t+1];ret=np.diff(s,axis=1)/s[:,:-1]
                cc=(s[:,-1]/s[:,0])**(365.2425/(dates[t]-dates[a]).days)-1
                ddmax=(1-s/np.maximum.accumulate(s,axis=1)).max(1)
                sr=ret.mean(1)/np.sqrt((np.minimum(0,ret)**2).mean(1))
                rk.append(pd.DataFrame(dict(C=cc/ddmax,S=sr,G=cc)).rank(ascending=False))
            z=rk[0]+rk[1]
            for i,score in enumerate([2*z.C+z.S,z.G]):
                k=idx[score.idxmin()];assert choices[j,i]==k
                sl=slice(mo[j],mo[j+1])
                for data in [ids,weights]:np.testing.assert_equal(data[nomi.index(selezione[i]),sl],data[k,sl])
                n+=1
        # Ricostruzione delle quattro azioni con calcolo separato dalla produzione.
        nd=f[:,:,:12].reshape(len(ix),2,4,3);bl=bench[:,:,:12].reshape(nd.shape)
        parts=(2*nd[:,:,:,0]+2*nd[:,:,:,1]-3*nd[:,:,:,2]+bl[:,:,:,2])/4+cost
        np.testing.assert_allclose(U,np.median(parts,2),atol=1.e-12)
        active=weights[1,ix]>0
        qc=np.zeros_like(code[0])
        for r in range(len(ix)):
            for c in range(2):
                u=U[r,c];k=ids[1,ix[r],c]
                if not active[r,c] or not np.isfinite(u):continue
                t=ix[r]
                assert np.isclose(weak[r,c],L[t+63,k]-L[t+58,k])
                if weak[r,c]<=np.log(.97) and f[r,c,12]>=.5:continue
                if u< -cost:qc[r,c]=2 if u< -2*cost else 1
            targets=np.flatnonzero(qc[r])
            if len(targets):
                col=min(targets,key=lambda j:U[r,j])
                if val[r]>max(.002+cost,.002+2*cost+U[r,col]):qc[r,col]=3
        np.testing.assert_equal(qc,code[0])
        r,c=np.nonzero(active)
        t=ix[r];old=ids[1,t,c];y=f[r,c];null=bench[r,c];act=qc[r,c]
        assert keep[old].all()
        valid=0
        def quality(h,label,x,pred,naive,eligible):
            ok=eligible&np.isfinite(x)&np.isfinite(pred)&np.isfinite(naive)
            for tag,b in [('tutte',ok),('distanziate',ok&far)]:
                yt=x[b];s=pred[b];a=naive[b]
                risk=np.mean((s-yt)**2);triv=np.mean((a-yt)**2)
                qq.append([m,g,h,label,tag,len(s),s.mean(),yt.mean(),risk,triv,int(risk<triv),auc((yt>0).astype(float),s)])
        for i,h in enumerate(H):
            far=np.zeros(len(t),bool);seen={}
            for b,(tt,k) in enumerate(zip(t,old)):
                if seen.get(k,0)<=tt:far[b]=True;seen[k]=tt+h
            gross=ap[np.minimum(t+h,end),old]/ap[t,old]-1
            net=netto(gross);ok=(t+h<=end)&np.isfinite(gross)
            np.testing.assert_allclose(net[ok],((1+gross[ok])*4750*.9985-4750*1.0015-2)/4750,atol=1.e-12)
            for j,(label,x) in enumerate([('netto',net),('rialzo',np.maximum(net,0)),('perdita',np.maximum(-net,0))]):
                quality(h,label,x,y[:,3*i+j],null[:,3*i+j],ok)
            quality(h,'differenza',net,y[:,3*i+1]-y[:,3*i+2],null[:,3*i+1]-null[:,3*i+2],ok)
            if h==5:
                isweak=weak[r,c]<=np.log(.97)
                path=L[64+np.minimum(t[:,None]+np.arange(5),end-1),old[:,None]]
                success=(np.max(path,1)>=L[t+58,old]).astype(float)
                recok=isweak&(t+h<=end)&np.isfinite(path).all(1)&np.isfinite(y[:,12])
                quality(h,'recupero',success,y[:,12],null[:,12],recok)
                for tag,flag in [('tutti',recok),('veto',recok&veto[r,c]),('nessun_veto',recok&~veto[r,c]),('taglio_annullato',recok&veto[r,c]&(U[r,c]< -cost))]:
                    ww.append([m,g,tag,int(flag.sum()),int(success[flag].sum()),np.mean(y[flag,12]),np.mean(success[flag]),np.nanmean(gross[flag&ok])*100])
            valid+=int((ok&np.isfinite(y[:,3*i])).sum())
        # Confronto fino alla revisione successiva della coppia, oppure a cinque sedute.
        for horizon,stop in [('revisione',np.r_[ix[1:],end][r]),('cinque',t+5)]:
            ex=np.minimum(stop,end);ca=cand[r]
            returns=ap[ex,old]/ap[t,old]-1
            ar=ap[ex,ca]/ap[t,ca]-1
            cash=-returns-.0015*(2+returns)-2/4750
            swap=ar-returns-.0015*(4+returns+ar)-4/4750
            for tag,mask,z in [('riduzione',act==1,cash/2-1/4750),('uscita',act==2,cash),('scambio',act==3,swap),('scambio_vs_cassa',act==3,swap-cash),('cassa_su_tagli',np.isin(act,[1,2]),cash),('veto',veto[r,c]&(U[r,c]< -cost),cash)]:
                ok=mask&(stop<=end)&np.isfinite(z);v1=z[ok]*100
                aa.append([m,g,horizon,tag,int(mask.sum()),len(v1),int((v1>0).sum()),np.mean(v1),np.median(v1),np.nanmean(returns[ok])*100])
        for k,b in zip(nuove,code):
            ac=b[weights[nomi.index('BP' if k.startswith('BP_') else 'TEMPI'),ix]>0]
            zz.append([m,g,k,len(ac),*np.bincount(ac,minlength=5)])
        dd.append([m,g,n,len(ix),len(rd),len(r),valid,int((act>0).sum())])
    return qq,aa,zz,dd,ww
def job(m):return run(m,gruppi)
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:tabs=list(zip(*pool.map(job,aree)))
    for ls,name,cols in zip(tabs,['qualita','azioni','interventi','verifiche','recupero'],[
        'area gruppo giorni stima griglia casi atteso osservato mse mse_media meglio auc',
        'area gruppo orizzonte azione segnali validi utili vantaggio_pp mediana_pp titolo_pp',
        'area gruppo metodo revisioni mantiene dimezza vende sostituisce variabile',
        'area gruppo selezioni revisioni con_alternativa posti esiti azioni',
        'area gruppo fascia casi recuperi p_stimata p_osservata rendimento5_pp']):
        df=pd.DataFrame(sum(ls,[]),columns=cols.split());save(name,df)
        if name=='verifiche':print(df.sum(numeric_only=True))
