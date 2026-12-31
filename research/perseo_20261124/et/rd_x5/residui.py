from base import *
from dati import market
from sklearn.metrics import roc_auc_score
assert (P/'rumore.ok').exists() and (P/'replica.ok').exists()
amount=[];scores=[];cuts=[];bands=[];audit=[]
def prior(k,f,hit,n,s):
    # Niente aggiornamento nel mezzo della giornata. Contrazione con la sola storia disponibile.
    def history(c):
        return np.r_[0,np.cumsum(c,axis=0)[:-1]] if c.ndim==1 else np.vstack([np.zeros((1,c.shape[1])),np.cumsum(c,0)[:-1]])
    nn=history(np.bincount(k,minlength=n));yy=history(np.bincount(k,weights=hit,minlength=n))
    overall=np.divide(yy,nn,out=np.full(n,np.nan),where=nn>0)
    tab=history(np.bincount(k*s+f,minlength=s*n).reshape(n,s));num=history(np.bincount(k*s+f,weights=hit,minlength=s*n).reshape(n,s))
    return overall[k],(num[k,f]+20*overall[k])/(tab[k,f]+20)
def resample(cols,m,months):
    # Media per richiesta. Il campionamento tiene uniti giorni, ordini e scenari di ciascun mese.
    n=len(months);rng=np.random.default_rng(31122026)
    ind=((rng.integers(0,n,(4999,(n+2)//3,1))+np.arange(3))%n).reshape(4999,-1)[:,:n]
    samples=[];base=[]
    for key,df in cols.items():
        tab=df.groupby('mese').delta.agg(['sum','count']).reindex(months,fill_value=0)
        num=tab['sum'].to_numpy();den=tab['count'].to_numpy();base.append(num.sum()/den.sum())
        samples.append(num[ind].sum(1)/den[ind].sum(1))
    s=np.array(samples).T;b=np.array(base)
    assert np.isfinite(s).all()
    se=s.std(0,ddof=1);q=np.quantile((abs(s-b)/np.maximum(se,1.e-14)).max(1),.95)
    for i,(sc,key,control) in enumerate(cols):
        bands.append(dict(area=m,scenario=sc,obiettivo=key,controllo=control,guadagno=b[i],inf=b[i]-q*se[i],sup=b[i]+q*se[i]))
def run(m):
    t=pd.read_parquet(Q/f'{m}_quantita.parquet').reset_index(drop=True)
    d=market(m);dates=d['days'];v=d['v']
    med=pd.DataFrame(v).rolling(20).median().shift().to_numpy()
    with np.errstate(divide='ignore',invalid='ignore'):
        cap=np.where(med>0,np.minimum(v/med,1.),np.nan)
    results=[];cols={}
    for sc,g in t.groupby('scenario'):
        k=g.k.to_numpy(int);j=g.j.to_numpy(int);sent=abs(g.inviate.to_numpy())
        rate=.1 if sc[0]=='c' else .01
        limit=g.volume_precedente.to_numpy()*rate
        group=np.searchsorted([.25,.5,.75],sent/limit,side='left')
        sat=(sent==np.floor(limit))
        use=(g.data.dt.year>=2024).to_numpy()&g.osservato63.to_numpy()
        a=g.loc[use].copy()
        a['satura']=sat[use];a['classe']=group[use]
        assert k[use].min()>=83
        pos=k[use,None]+np.arange(-63,0);assert np.all(pos<k[use,None])
        h=cap[pos,j[use,None]]
        assert (np.isfinite(h).sum(1)>=42).all()
        f=np.minimum(np.floor(limit[use,None]*h),sent[use,None])/sent[use,None]
        np.testing.assert_array_equal(np.minimum(np.floor(limit[use]*np.nanmean(h,1)),sent[use])/sent[use],a.storico)
        a['media_frazione']=np.nanmean(f,axis=1);a['mediana_frazione']=np.nanmedian(f,axis=1)
        a['empirica']=np.nanmean(np.where(np.isfinite(f),f<1,np.nan),axis=1)
        for key in ['fisico','eseguito']:
            y=(g[key].to_numpy()<1).astype(float);true=y[use]
            overall,control=prior(k,group,y,len(dates),4)
            _,extra=prior(k,group+4*sat.astype(int),y,len(dates),8)
            a['tasso']=overall[use];a['fasce']=control[use];a['fasce_sat']=extra[use]
            assert np.isfinite(a[['tasso','fasce','fasce_sat']]).all().all()
            # Ricalcolo su tre prefissi dei controlli storici.
            for x in np.unique(k[use])[[0,len(np.unique(k[use]))//2,-1]]:
                b=k<x;cur=k==x
                np.testing.assert_allclose(overall[cur],y[b].mean())
                for band in np.unique(group[cur]):
                    ref=b&(group==band)
                    np.testing.assert_allclose(control[cur&(group==band)],(y[ref].sum()+20*y[b].mean())/(ref.sum()+20))
            for method in ('mediana','storico','calendario','media_frazione','mediana_frazione'):
                err=a[method]-a[key]
                amount.append(dict(area=m,scenario=sc,obiettivo=key,stima=method,n=len(a),mae=100*abs(err).mean(),
                        mse=(err**2).mean(),rmse=100*np.sqrt((err**2).mean()),bias=100*err.mean()))
            for method in ('tasso','rapporto','fasce','fasce_sat','empirica'):
                score=a[method].to_numpy()
                # Quinto ex post solo per descrivere l'ordinamento, soglia mai usata su ordini.
                ranks=pd.Series(-score).rank(method='min').to_numpy()
                top=ranks<=len(ranks)/5
                below=(ranks<=np.floor(len(ranks)/5))&(ranks<ranks[top].max())
                margin=top&~below
                prop=(len(ranks)//5-below.sum())/margin.sum()
                w=below.astype(float)+prop*margin
                assert abs(w.sum()-len(a)//5)<1.e-6
                scores.append(dict(area=m,scenario=sc,obiettivo=key,metodo=method,ordini=len(a),eventi=true.sum(),
                    giorni=a.data.nunique(),prezzo=a.no_prezzo.sum(),tasso=true.mean(),previsto=score.mean() if method!='rapporto' else np.nan,
                    brier=((score-true)**2).mean() if method!='rapporto' else np.nan,
                    auc=roc_auc_score(true,score) if 0<true.mean()<1 else np.nan,precisione_top=np.average(true,weights=w),
                    copertura_top=w@true/true.sum() if true.sum() else np.nan))
                if method in ['tasso','fasce','fasce_sat']:
                    cols[(sc,key,method)]=pd.DataFrame(dict(mese=a.data.dt.to_period('M'),delta=(score-true)**2-(a.empirica-true)**2))
            for flag in [0,1,2,3,4]:
                idx=(np.where(sat[use],4,group[use])==flag)
                if not idx.any():continue
                cuts.append(dict(area=m,scenario=sc,obiettivo=key,fascia=['0_25','25_50','50_75','75_100','limite_intero'][flag],
                       n=idx.sum(),eventi=true[idx].sum(),reale=true[idx].mean(),empirica=a.empirica.to_numpy()[idx].mean(),
                       fasce=a.fasce.to_numpy()[idx].mean(),fasce_sat=a.fasce_sat.to_numpy()[idx].mean()))
            results.append(a.assign(obiettivo=key).copy())
        audit.append(dict(area=m,scenario=sc,richieste=len(a),prezzo=a.no_prezzo.sum(),volume=(a.fisico<1).sum(),
           entrambi=((a.fisico<1)&a.no_prezzo).sum(),senza_barra=a.no_barra.sum(),mancate=(a.eseguito<1).sum(),
           altre=((a.eseguito<1)&(a.fisico==1)&~a.no_prezzo&~a.no_barra).sum()))
    pd.concat(results).to_parquet(Q/f'{m}_residui.parquet',index=False,compression='zstd')
    months=pd.period_range('2024-01',t.data.max().to_period('M'),freq='M')
    resample(cols,m,months)
if __name__=='__main__':
    for m in ('TR','EU','USA'):
        run(m);print(m,'ok',flush=True)
    for a,k in [(amount,'quote'),(scores,'incompletezza'),(cuts,'fasce'),(bands,'bande_ordini'),(audit,'cause')]:save(a,k)
