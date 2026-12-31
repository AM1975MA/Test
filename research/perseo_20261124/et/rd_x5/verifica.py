from base import *
from sklearn.metrics import roc_auc_score
assert (P/'prob.ok').exists() and (P/'replica_prob.ok').exists()
summary=[];checks=[];acq=[];logs=[]
def recal(x,y,dates):
    ok=np.isfinite(x)&np.isfinite(y)
    n=ok.sum(1)
    w=weights(ok);xm=(w*np.nan_to_num(x)).sum(1);ym=(w*np.nan_to_num(y)).sum(1)
    months=np.flatnonzero(~dates.to_period('M').duplicated())
    p=np.full_like(x,np.nan)
    for start,end in zip(months,np.r_[months[1:],len(dates)]):
        train=np.arange(start-43,max(-1,start-43-24*21),-21)
        train=train[n[train]>=10]
        if len(train)<6:continue
        assert np.all(-np.diff(train)>=21) and train.max()+1+21<=start-21
        a=xm[train].mean();b=ym[train].mean()
        xx=np.where(ok[train],x[train]-a,0.);yy=np.where(ok[train],y[train]-b,0.)
        den=np.sum(w[train]*xx**2);num=np.sum(w[train]*xx*yy)
        slope=max(0,(num+.25)/(den+.25))
        p[start:end]=np.clip(b+slope*(x[start:end]-a),0.,1.)
    return p
def run(m):
    a=pd.read_parquet(Q/f'{m}_prob_21.parquet')
    b=pd.read_parquet(Q/f'{m}_x5.parquet');b=b[b.puro]
    np.testing.assert_array_equal(a[['t','j']],b[['t','j']])
    t=a.t.to_numpy()-a.t.min();j=pd.factorize(a.j)[0]
    idx=pd.read_parquet(Q/f'{m}_fattori.parquet').index
    dates=idx[a.t.min():a.t.max()+1]
    a['estremo']=a.ultimo+a.primo;y=grid(a,'estremo',t,j)
    a['comune']=b.comune.to_numpy()
    common=grid(a,'comune',t,j)==1
    cols={};roc={};hi={};lo={};mse={};mse_re={};allok=None
    for model in ['anno','completo']:
        a[model]=np.clip(a['ultimo_'+model]+a['primo_'+model],0,1)
        p=grid(a,model,t,j);f=recal(p,y,dates)
        for k in (len(dates)//2,len(dates)-31):
            yy=y[:k].copy();yy[-22:]=np.nan
            np.testing.assert_allclose(f[:k],recal(p[:k],yy,dates[:k]),equal_nan=True,atol=1.e-10)
        a[model+'_agg']=f[t,j]
        ok=np.isfinite(f)&np.isfinite(y)
        if allok is not None:assert np.array_equal(ok,allok)
        allok=ok
        for scope in ['storico','dal2023']+(['senza_EU'] if m=='TR' else []):
            valid=np.isfinite(p)
            if scope=='senza_EU':valid&=~common
            if scope=='dal2023':valid&=(dates>='2023-02-01')[:,None]
            v=valid&np.isfinite(y);v&=(v.sum(1)>=10)[:,None]
            low,mid,high=code(p,valid);good=(v&low).any(1)&(v&high).any(1)
            use=v&good[:,None]
            r=rank(p,use);positive=use&(y==1);n=positive.sum(1);neg=use.sum(1)-n
            den=n*neg
            auc=np.divide(np.where(positive,r,0).sum(1)-n*(n+1)/2,den,out=np.full(len(y),np.nan),where=den>0)
            for i in np.flatnonzero(den>0)[::250]:
                assert abs(auc[i]-roc_auc_score(y[i,use[i]],p[i,use[i]]))<1.e-10
            calibrated=use&ok
            risk=mean(y,use&high);quiet=mean(y,use&low)
            before=mean((y-p)**2,calibrated);after=mean((y-f)**2,calibrated)
            summary.append(dict(area=m,insieme=scope,modello=model,n=np.isfinite(auc).sum(),auc=np.nanmean(auc),alto=np.nanmean(risk),basso=np.nanmean(quiet),
               n_cal=np.isfinite(before).sum(),inizio=dates[np.isfinite(before)][0].date(),prima=np.nanmean(before),dopo=np.nanmean(after),
               prev_alto=np.nanmean(mean(p,high&calibrated)),cal_alto=np.nanmean(mean(f,high&calibrated)),reale_alto=np.nanmean(mean(y,high&calibrated))))
            if scope=='storico':
                roc[model]=auc;hi[model]=risk;lo[model]=quiet
                mse[model]=before;mse_re[model]=after
    cols={'auc':roc['completo']-roc['anno'],'alto':hi['completo']-hi['anno'],
          'separazione':hi['completo']-lo['completo']-hi['anno']+lo['anno'],
          'triennio_grezzo':mse['anno']-mse['completo'],'triennio_ricalibrato':mse_re['anno']-mse_re['completo'],
          'ricalibrazione':mse['completo']-mse_re['completo']}
    tab=pd.DataFrame(cols,index=dates);tab=tab.loc[tab.notna().any(axis=1).idxmax():]
    tab.to_csv(Q/f'giorni_{m}_verifica.csv')
    for block in (42,126):
        mu,se,l,u=boot(tab.to_numpy(),block=block)
        for i,k in enumerate(cols):
            checks.append(dict(area=m,metrica=k,blocco=block,n=tab[k].count(),guadagno=mu[i],inf=l[i],sup=u[i]))
    orders=pd.read_parquet(Q/f'{m}_quantita.parquet').query("scenario=='c1' and tipo=='acquisto'")
    merges=orders.merge(a[['data','j','estremo','anno','completo','anno_agg','completo_agg']].rename(columns={'data':'vigilia'}),
              on=['vigilia','j'],how='left',validate='1:1')
    d=merges.dropna(subset=['estremo','anno_agg','completo_agg'])
    for k in ('anno','completo','anno_agg','completo_agg'):
        err=(d[k]-d.estremo)**2
        acq.append(dict(area=m,metodo=k,ordini=len(merges),validi=len(d),date=d.data.nunique(),linee=d.j.nunique(),
              previsto=d[k].mean(),osservato=d.estremo.mean(),brier=err.mean(),per_data=err.groupby(d.data).mean().mean()))
    a[['data','j','anno','completo','anno_agg','completo_agg','estremo']].to_parquet(Q/f'{m}_ricalibrazione.parquet',index=False,compression='zstd')
for m in ('TR','EU','USA'):
    run(m);print(m,'ok',flush=True)
for a,k in [(summary,'verifica'),(checks,'bande_verifica'),(acq,'verifica_acquisti')]:save(a,k)
