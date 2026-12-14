"""Confronti appaiati. I blocchi ricampionano mesi interi per tutti i mercati."""
from stima import *
import warnings
warnings.filterwarnings("ignore",message="Mean of empty slice")
T=len(MONTHS)
contrasti=[x+y for x,y in pairs]
O=['Brier','MSE','Modulo','Corretti']
def score(x):
    return np.sqrt(np.maximum(x,0))
def riepilogo(a,ix,fo,y,n,sel):
    # Dimensioni: strumento, mese, modello H/B/O/T/P/C/Z, metrica
    j,mo=a['j'][ix],a['mo'][ix]
    z=np.flatnonzero(np.isfinite(y)&np.isfinite(fo[:,0,0])&sel)
    idx=(j[z]*T+mo[z]).astype(int)
    num=np.bincount(idx,minlength=n*T)
    active=np.where(num>0,num,np.nan)
    f=np.empty((n*T,7,4))
    for k in range(7):
        for r in range(4):
            pred=fo[z,k,r%3].astype(float) if k<6 else (.5 if r%3==0 else 0.)
            actual=y[z]
            if r==3:loss=((pred>.5)==(actual>0)).astype(float)
            else:
                target=[actual>0,actual,abs(actual)][r]
                loss=(pred-target)**2
            f[:,k,r]=np.bincount(idx,loss,minlength=n*T)/active
    return num.reshape(n,T),f.reshape(n,T,7,4)
def deltas(s):
    return np.stack([s[...,MODELS.index(b),:]-s[...,MODELS.index(c),:] for c,b in pairs],axis=-2)
def conta(aa):
    return np.isfinite(aa[...,0,0]).sum(-1)
def annata(f,k):
    return np.nanmean(f[:,k],axis=1)
def dati_linee(m,names,num,sc,modo,h):
    res=pd.DataFrame({'market':m,'ticker':names,'modo':modo,'h':h,'n':num.sum(1),'mesi':(num>0).sum(1),
                      'inizio':(num[:,:24]>0).sum(1),'fine':(num[:,24:]>0).sum(1)})
    rows={}
    med=np.nanmean(sc,axis=1)
    for k,model in enumerate(MODELS+['Z']):
        for r in range(4):rows[model+'_'+O[r]]=med[:,k,r]
    if h==21 and modo=='singolo':
        delta=deltas(sc)[:,:,:,:2]
        avg=np.nanmean(delta,axis=1)
        for tag,v in [('tot',avg),('prima',annata(delta,slice(0,24))),('dopo',annata(delta,slice(24,None))),
                 ('senza', (np.nansum(delta,axis=1)-np.max(np.where(np.isfinite(delta),delta,-np.inf),axis=1))/np.maximum(1,res.mesi.to_numpy()[:,None,None]-1))]:
            for k,co in enumerate(contrasti):
                for r in range(2):rows[co+'_'+O[r]+'_'+tag]=np.where(res.mesi>1,v[:,k,r],np.nan)
    return pd.concat([res,pd.DataFrame(rows)],axis=1)
def campiona(block):
    rng=np.random.default_rng(20261214)
    b=rng.integers(T,size=(12000,(T+block-1)//block))
    sample=((b[:,:,None]+np.arange(block))%T).reshape(12000,-1)[:,:T]
    counts=np.zeros((12000,T))
    np.add.at(counts,(np.arange(12000)[:,None],sample),1)
    return counts-1.
def conf(x,block):
    a=campiona(block)
    obs=np.nanmean(x,axis=1)
    centered=np.nan_to_num(x-obs[:,None])/np.maximum(1,np.isfinite(x).sum(axis=1))[:,None]
    st=[];mx=np.zeros(len(a))
    for k in range(0,len(x),300):
        b=a@centered[k:k+300].T
        se=b.std(0,ddof=1);st.extend(se)
        mx=np.maximum(mx,np.max(abs(b)/np.maximum(se,1e-18),axis=1))
    c=np.quantile(mx,.95)
    return obs,np.array(st),c
def analisi():
    records=[];monthly=[];single=[];single_d=[];other=[];macro=[];forecasts=[]
    for m in MK:
        a=carica(m);d,names,cl,op=dati(m)
        ix=np.load(OUT/f'{m}_indici.npy')
        mo=a['mo'][ix];i=a['i'][ix];j=a['j'][ix]
        for h in HOR+['M']:
            print(m,h)
            y=a['r'+str(h)][ix]
            with np.load(OUT/f'{m}_{21 if h=="M" else h}.npz') as raw:
                for mode in ['singolo','comune']+(['consecutive'] if h==21 else []):
                    fo=raw['comune' if mode=='comune' else 'singolo']
                    mask=a['clean'][ix] if mode=='consecutive' else np.ones(len(ix),bool)
                    num,sc=riepilogo(a,ix,fo,y,len(names),mask)
                    sm=np.nanmean(sc,axis=0);med=np.nanmean(sm,axis=0)
                    if mode!='consecutive':
                        df=dati_linee(m,names,num,sc,mode,h)
                        if mode=='singolo' and h==21:
                            single.append(df);single_d.append(deltas(sc)[:,:,:,:2])
                        else:other.append(df)
                    if mode=='singolo' and h==21:
                        macro.append(deltas(sm)[:,:,:2])
                        # Sintesi delle probabilità prima di ogni mese e conteggio previsioni emesse
                        take=np.flatnonzero(calendario(d)[1][i]>=0)
                        table=pd.DataFrame(dict(market=m,ticker=names[j[take]],date=d[i[take]],cut=d[i[take]-1],train=raw['train'][take],
                          ago=a['prev'][ix[take]],now=a['state'][ix[take]],clean=a['clean'][ix[take]],r21=y[take],rM=a['rM'][ix[take]]))
                        for g in ['singolo','comune']:
                            zz=raw[g][take]
                            for k,mod in enumerate(MODELS):
                                for r,target in enumerate(['p','r','abs']):table[g[0]+mod+target]=zz[:,k,r]
                        forecasts.append(table)
                    for k,model in enumerate(MODELS+['Z']):
                        for u,mm in enumerate(MONTHS):
                            monthly.append([m,mode,h,model,str(mm),int(num[:,u].sum()),int((num[:,u]>0).sum()),*sm[u,k]])
                    for kk,(aug,base) in enumerate(pairs):
                        x=MODELS.index(aug);b=MODELS.index(base)
                        dd=sm[:,b]-sm[:,x]
                        for r,t in enumerate(O[:3]):
                            diff=dd[:,r];a1=med[b,r];a2=med[x,r]
                            records.append([m,mode,h,t,aug+base,int(num.sum()),int((num.sum(1)>0).sum()),int((num.sum(0)>0).sum()),
                            a1,a2,med[0,r],med[6,r],a1-a2,100*(1-a2/a1),np.nanmean(diff[:24]),np.nanmean(diff[24:]),
                            (np.nansum(diff)-np.nanmax(diff))/(np.isfinite(diff).sum()-1),med[x,3],med[b,3],
                            int(np.isfinite(fo[:,0,0][mask]).sum()) if h!='M' else int(np.isfinite(fo[calendario(d)[1][i]>=0,0,0]).sum())])
        del a,fo
    scores=pd.DataFrame(records,columns='market modo h metrica contrasto n strumenti mesi base esteso H Z delta gain_pct prima dopo senza acc_esteso acc_base emesse'.split())
    salva(scores,'sintesi.csv')
    salva(pd.DataFrame(monthly,columns=['market','modo','h','modello','mese','n','strumenti']+O),'mensili.csv.gz')
    salva(pd.concat(forecasts,ignore_index=True),'previsioni_mese.csv.gz')
    salva(pd.concat(other,ignore_index=True),'dettaglio.csv.gz')
    xx=np.stack(macro).transpose(0,2,3,1).reshape(-1,T)
    met=scores.query("modo=='singolo' and h==21 and metrica!='Modulo'").copy().reset_index(drop=True)
    for bl in [6,3,12]:
        obs,se,c=conf(xx,bl)
        np.testing.assert_allclose(obs,met.delta,rtol=1.e-7,atol=1e-14)
        met['se'+str(bl)]=se;met['cut'+str(bl)]=c
        met['lo'+str(bl)]=obs-se*c;met['hi'+str(bl)]=obs+se*c
    salva(met,'bande.csv')
    tt=pd.concat(single,ignore_index=True);keep=tt.mesi>=36
    v=np.concatenate(single_d)[keep].transpose(0,2,3,1).reshape(-1,T)
    print('famiglia congiunta',v.shape)
    obs,se,c=conf(v,6)
    delta=obs.reshape(-1,5,2);se=se.reshape(-1,5,2)
    for k,(aug,base) in enumerate(pairs):
        for r,t in enumerate(O[:2]):
            stem=aug+base+'_'+t+'_'
            np.testing.assert_allclose(delta[:,k,r],tt.loc[keep,stem+'tot'],rtol=1.e-8,atol=1.e-15)
            tt.loc[keep,stem+'lo']=delta[:,k,r]-c*se[:,k,r]
            tt.loc[keep,stem+'hi']=delta[:,k,r]+c*se[:,k,r]
            tt[stem+'candidato']=(keep&(tt.inizio>=12)&(tt.fine>=12)&(tt[stem+'lo']>0)&(tt[stem+'prima']>0)&
                (tt[stem+'dopo']>0)&(tt[stem+'senza']>0)&(tt[aug+'_'+t]<tt['H_'+t])&((r==0)|(tt[aug+'_'+t]<tt['Z_'+t])))
    tt['cut']=c
    salva(tt,'strumenti21.csv.gz')
    print('cut',c,'idonei',sum(keep),'candidati',tt.filter(like='candidato').sum().to_dict())
if __name__=='__main__':analisi()
