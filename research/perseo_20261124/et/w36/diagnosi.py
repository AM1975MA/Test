"""Analisi dei risultati congelati. Nessun aggiornamento dei portafogli."""
from regole import *
def single(job):
    g,m=job
    L,ap=bank[m]
    with np.load(prev.q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    with np.load(Q/f'fit_{g}_{m}.npz') as ar:
        ix=ar['ix'];r,n,h=ar['pred'].transpose(1,0,2,3);aux=ar['aux']
        qt=ar['quant'];alt=ar['alt'];log=ar['log']
    with np.load(Q/f'run_{g}_{m}.npz') as ar:
        days=pd.DatetimeIndex(ar['dates']);acts=ar['azioni'];w=ar['pesi']
    ids=z['BP_ids'][ix];end=len(days)-1;k=np.flatnonzero(z['keep'])
    keep=(w[names.index('RELATIVA'),ix]>0)&(ids<len(z['keep']))&np.isfinite(r[:,:,0])
    x=(r+n)/2;ii=ids.clip(0,len(z['keep'])-1)
    # Frequenza storica condizionata alla flessione del 3%, su dati disponibili a t-26
    wk=np.r_[True,np.diff(days[:-1].isocalendar().week.to_numpy(int))!=0]
    p0=np.full((len(ix),4),np.nan);history=[];j=0;ti=ix[wk[ix]]
    for t in log[:,0].astype(int):
        while j<len(ti) and ti[j]+26<=t:
            s=ti[j];j+=1
            base=L[s+58,k];decline=(L[s+63,k]-base)<=np.log(.97)
            path=L[s+64:s+85,k]
            ok=decline&np.isfinite(path).all(0)
            if ok.any():history.append((np.maximum.accumulate(path[:,ok],axis=0)[np.array(H)-1]>=base[ok]).mean(1))
        if len(history)>=26:p0[ix>=t]=np.mean(history,axis=0)
    perf=[]
    for b,hz in enumerate(H):
        sel=keep&((ix+hz<=end)[:,None])
        t,c=np.where(sel);jj=ii[t,c];origin=ix[t]
        real=ap[origin+hz,jj]/ap[origin,jj]-1
        target=L[origin+58,jj];L1=L[origin[:,None]+64+np.arange(hz),jj[:,None]]
        ok=np.isfinite(real)
        gain=[]
        for mod in [h,r,n,x]:
            err=mod[t,c,b]-real
            gain.append(np.mean(err[ok]**2))
        good=np.isfinite(L1).all(1)&np.isfinite(p0[t,b])&(aux[t,c,0]<=np.log(.97))
        actual=(L1.max(1)>=target).astype(float)
        bri=[np.mean((p[good]-actual[good])**2) for p in [p0[t,b],h[t,c,b+8].clip(0,1),x[t,c,b+8].clip(0,1)]]
        prob=(qt[t,c,b*3]<=real)&(real<=qt[t,c,b*3+2])
        perf.append([m,g,hz,ok.sum(),*gain,good.sum(),*bri,prob[ok].mean()])
    t,c=np.where(keep&((ix+5<=end)[:,None]));jj=ii[t,c];i=ix[t]
    r2=ap[i+2,jj]/ap[i,jj]-1;r5=ap[i+5,jj]/ap[i,jj]-1
    jalt=alt[t].clip(min=0);s5=ap[i+5,jalt]/ap[i,jalt]-1
    values=np.stack([np.zeros(len(t)),-.5*r5-.0015-2/4750,-r5-fee,-.5*(r5-r2)-.0015-2/4750,-r2-fee,s5-r5-2*fee],1)
    measures=[]
    for name in ['PURO','FISSA','DINAMICA','CODA','MEDIA','MEDIA_D','CAMBIO','RETE','RETE_D','QUANTILI']:
        proposals=acts[rules.index(name),t,c]
        v=values[np.arange(len(t)),proposals]
        use=(proposals>0)&np.isfinite(v)
        measures.append([m,g,name,0,(proposals>0).sum(),use.sum(),len(set(i[use])),(v[use]>0).sum(),v[use].sum()*100,np.mean(v[use])*100])
        if name in ['FISSA','DINAMICA']:
            ag=acts[rules.index('PURO'),t,c];miss=(proposals==0)&(ag>0)
            assert ((ag==proposals)|(proposals==0)).all()
            a1=values[np.arange(len(t)),ag];use=miss&np.isfinite(a1)
            measures.append([m,g,name,1,miss.sum(),use.sum(),len(set(i[use])),(a1[use]>0).sum(),a1[use].sum()*100,np.mean(a1[use])*100])
    return perf,measures
def count():
    u=pd.read_csv(Q/'universi.csv.gz')
    idx=['area','gruppo'];rows=[]
    def cmp(a,b,label):
        x=a.set_index(idx);y=b.set_index(idx);assert len(a)==len(b)==93
        d=x[['CAGR','maxDD','Calmar','Sortino','esposto','ordini']]-y[['CAGR','maxDD','Calmar','Sortino','esposto','ordini']]
        for m in aree:
            r=d.loc[m].drop(index='FULL');joint=(r.Calmar>1.e-9)&(r.Sortino>1.e-9)
            opp=(r.Calmar< -1.e-9)&(r.Sortino< -1.e-9)
            same=(r.Calmar.abs()<1.e-9)&(r.Sortino.abs()<1.e-9)
            rows.append([m,label,*d.loc[m,'FULL'],*r.median(),joint.sum(),opp.sum(),same.sum()])
    pr=u.query("scenario=='cap_rit'")
    for a,b in [('DINAMICA','FISSA'),('DINAMICA','PURO'),('FISSA','PURO'),('CODA','DINAMICA'),('MEDIA_D','CODA'),('MEDIA_D','RETE_D'),('RETE','PURO'),('MEDIA','PURO'),('MEDIA_D','MEDIA'),('INSIEME','MEDIA_D'),('INSIEME','PARI'),('COPPIA','PROPORZIONE'),('SECONDA','RELATIVA'),('RETE_D','RETE')]:
        cmp(pr[pr.metodo==a],pr[pr.metodo==b],a+'-'+b)
    for k in ['INSIEME','RELATIVA']:
        for sc in ['rinvio','rinuncia','vol10']:
            cmp(u[(u.scenario==sc)&(u.metodo==k)],pr[pr.metodo==k],k+'_'+sc+'-cap_rit')
    cols='CAGR maxDD Calmar Sortino esposto ordini'.split()
    salva('contributi',rows,['area','confronto']+cols+['med_'+k for k in cols]+['entrambi','peggio','pari'])
if __name__=='__main__':
    count()
    bank={m:prev.loadmarket(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        a,b=zip(*pool.map(single,[(g,m) for g in gruppi for m in aree]))
    salva('posizioni',sum(a,[]),'area gruppo h casi mse_media mse_ridge mse_rete mse_mix deboli brier_condizionato brier_generale brier_mix copertura'.split())
    salva('proposte',sum(b,[]),'area gruppo metodo rifiutate proposte valutabili date favorevoli somma_pp media_pp'.split())
