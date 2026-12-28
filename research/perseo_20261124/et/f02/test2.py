from metodi2 import *
def job(pair):
    g,m=pair;a=leggi(g,m);mo=a['mo'];days=pd.DatetimeIndex(a['days'])
    names=list(a['nomi_operativi']);n=len(names)
    codes=names+['grid_'+str(i) for i in range(len(a['grid']))]
    assert len(set(codes))==len(codes)==426 and codes[0]==base
    v=np.vstack([a['operativi'],a['grid']])
    unique,labels,js=distinct(v,codes)
    ref={hashlib.sha256(y.tobytes()).digest():i for i,y in enumerate(unique)}
    ind=np.array([ref[hashlib.sha256(y.tobytes()).digest()] for y in v])
    assert np.array_equal(unique[ind],v)
    r=mon(unique,mo)
    def ix(seq):return [names.index(k) for k in seq]
    pool={'tutti':np.arange(len(v)),'operativi':np.arange(n),'griglia':np.arange(n,len(v)),
            'modelli':ix([k+'_C_F' for k in mod[:4]]),'ruoli':ix([k+'_C_F' for k in ['R','PRIMO','SECONDO','DUE']]),
            'liquidita':ix(['R_'+t+'_F' for t in 'CKG']),'riesame':ix([k+'_C_R' for k in mod+['MIX']]),
            'pesi':[n,n+8],'esposizione':[n,n+4],'stop':[n,n+2],'rientro':[n,n+1]}
    families={k:np.unique(ind[z]) for k,z in pool.items()}
    segments={}
    for nfold,rem in [(8,4),(8,2)]:
        split=np.array_split(np.arange(82),nfold)
        for fold in itertools.combinations(range(nfold),rem):
            t=np.zeros(82,bool);t[np.concatenate([split[i] for i in fold])]=True
            tr=~t if rem==4 else np.convolve(t.astype(int),np.ones(5,dtype=int),mode='same')==0
            for mask in [t,tr]:
                active=np.flatnonzero(mask)
                for part in np.split(active,np.flatnonzero(np.diff(active)>1)+1):
                    l,u=mo[part[0]],mo[part[-1]+1]
                    if (l,u) not in segments:segments[l,u]=stats(unique[:,l:u+1])
    pv=[];comb=[];pvals=[]
    for rem in [4,2]:
        score0,short,gap,future=fold_metrics(r,mo,days,8,rem,segments)
        for k,pos in families.items():
            for j,crit in enumerate(['Sharpe','Economico']):
                comb.append([m,g,k,'CSCV' if rem==4 else 'CPCV',len(score0),short,gap,future,crit,len(pool[k]),len(pos),*pbo(score0[:,:,j,:][:,:,pos])])
    for k in ['tutti','operativi','modelli','ruoli','liquidita','riesame']:
        ix0=families[k]
        if len(ix0)<2:continue
        for start in [0,25]:
            for row in psr(r[ix0,start:],r[0,start:],[labels[i] for i in ix0],len(pool[k])):
                sr=row[8];ps=row[9]
                # Uso la stessa dispersione F02, aggiungendo soltanto il budget nominale del passato.
                den=ndtri(ps)
                extra=ndtr((sr-row[7]*cutoff(1028+len(pool[k])))*den/sr) if sr!=0 else np.nan
                pv.append([m,g,k,*row,extra])
    for L in (6,3,12):
        W=weights(82,L)
        for k,(cnt,i,j,*res) in test(r,0,families,L,W).items():
            pvals.append([m,g,L,k,cnt,labels[i] if cnt else '',labels[j] if cnt else '',*res])
    print(m,g,len(unique),flush=True)
    return pv,comb,pvals
if __name__=='__main__':
    check();checktest()
    jobs=parallel(job,U if not sys.argv[1:] else U[:3])
    for k,fields,rows in zip(['probabilita','pbo','multipli'],[
      'area gruppo famiglia mesi metodo primo nominali distinti N_eff N_eff_attivo sd_Sharpe Sharpe PSR PSR_HAC DSR_eff DSR_attivo DSR_distinti DSR_nom DSR_eff_HAC DSR_attivo_HAC DSR_distinti_HAC DSR_nom_HAC soglia_eff soglia_attiva soglia_distinti soglia_nom DSR_con_F01',
      'area gruppo famiglia tecnica tagli minimo_training distanza_minima tagli_futuro criterio nominali distinti sotto pari rango pari_interni interno esterno',
      'area gruppo L famiglia distinti migliore_RC migliore_SPA pb_RC pb_SPA statistica_SPA p_RC p_SPA'],zip(*jobs)):
        df=pd.DataFrame(sum(rows,[]),columns=fields.split());prv(k,df)
        full=df[df.gruppo=='FULL']
        if k=='probabilita':
            full=full[full.primo|full.metodo.isin([f'{k}_{t}_{r}' for k in mod+['MIX'] for t in 'CKG' for r in 'FR'])]
        save(k,full)
        u=df[df.gruppo!='FULL'].copy()
        if k=='multipli':
            u['entrambi']=(u.p_RC<=.05)&(u.p_SPA<=.05)
            save(k+'_meta',u.groupby(['area','famiglia','L']).agg(casi=('p_RC','count'),entrambi=('entrambi','sum'),med_RC=('p_RC','median'),med_SPA=('p_SPA','median')).reset_index())
        if k=='pbo':
            save(k+'_meta',u.groupby(['area','famiglia','tecnica','criterio']).agg(casi=('sotto','count'),mediana=('sotto','median'),med_pari=('pari','median')).reset_index())
