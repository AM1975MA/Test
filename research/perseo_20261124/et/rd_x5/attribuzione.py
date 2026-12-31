from base import *
from residui import resample,prior,bands
from logit import models
from dati import market
from sklearn.metrics import roc_auc_score
assert (P/'prob.ok').exists() and (P/'replica_prob.ok').exists()
events=[];comp=[];buys=[];fills=[];quality=[]
def test(m):
    all_scores={}
    old=pd.read_parquet(Q/f'{m}_quantita.parquet')
    for h in (5,21):
        a=pd.read_parquet(Q/f'{m}_prob_{h}.parquet')
        outcomes=pd.read_parquet(Q/f'{m}_code_{h}.parquet')
        assert np.array_equal(a[['data','j']],outcomes[['data','j']])
        dates=pd.read_parquet(Q/f'{m}_fattori.parquet').index
        pred=a.ultimo_vol.notna().to_numpy()
        obs=a.ultimo.notna().to_numpy()
        mature=pred&(a.t+1+h<len(dates)).to_numpy()
        available=pred&obs
        assert np.all(~available|mature)
        assert np.array_equal(outcomes.osservabile,obs)
        first,last=np.flatnonzero(available)[[0,-1]]
        ii=a.t.to_numpy()-a.t.min();jj=pd.factorize(a.j)[0]
        all_dates=dates[a.t.min():a.t.max()+1]
        r=outcomes.esito.to_numpy()
        yg=grid(outcomes,'esito',ii,jj)
        scores={}
        for model in models:
            down=a['ultimo_'+model].to_numpy();up=a['primo_'+model].to_numpy()
            extreme=down+up
            sign=down/np.maximum(extreme,1.e-12)
            y=a.ultimo.to_numpy()+a.primo.to_numpy()
            pg=grid(pd.DataFrame({'z':up-down}),'z',ii,jj)
            ic=corr(pg,yg,np.isfinite(pg)&np.isfinite(yg)) if model!='comune' else np.full(len(pg),np.nan)
            if model=='vol':
                q=grid(a,'ultimo_vol',ii,jj);lo,_,hi=code(q,np.isfinite(q))
                for label,mask in [('minimo',lo),('massimo',hi)]:
                    k=mask[ii,jj]&mature&(outcomes.n.to_numpy()>=10);ok=k&available
                    tab=pd.DataFrame(dict(data=a.data[ok],previsto=down[ok],frequenza=a.ultimo[ok])).groupby('data').mean()
                    quality.append(dict(area=m,H=h,gruppo=label,previsti=k.sum(),validi=ok.sum(),giorni=len(tab),**tab.mean().to_dict()))
            for event,y1,p1,sub in [('estremo',y,np.clip(extreme,0,1),available),
                    ('verso',a.ultimo.to_numpy(),sign,available&(y==1))]:
                sums=pd.DataFrame(dict(data=a.data[sub],osservato=y1[sub],previsto=p1[sub],brier=(y1[sub]-p1[sub])**2)).groupby('data').mean()
                scores[(event,model)]=sums.brier
                events.append(dict(area=m,H=h,evento=event,modello=model,giorni=len(sums),righe=sub.sum(),tagli=(extreme[sub]>1).sum(),
                  ic_saldo=np.nanmean(ic) if model!='comune' else np.nan,**sums.mean().to_dict()))
        for event in ('estremo','verso'):
            for b,c in [('comune','vol'),('comune','rischio'),('rischio','completo')]:
                all_scores[(h,event,b,c)]=scores[(event,b)]-scores[(event,c)]
        a['previsto']=np.clip(a.ultimo_vol+a.primo_vol,0,1)
        a['osservato']=a.ultimo+a.primo
        a['base']=a.ultimo_comune+a.primo_comune
        a['data_ordine']=a.data.map(pd.Series(dates[1:],index=dates[:-1]))
        b=old[old.tipo=='acquisto'].merge(a[['data_ordine','j','previsto','osservato','base']],how='left',left_on=['data','j'],
                                             right_on=['data_ordine','j'],validate='m:1')
        for sc,o in b.groupby('scenario'):
            g=o.dropna(subset=['previsto','osservato'])
            buys.append(dict(area=m,scenario=sc,H=h,ordini=len(o),nel_periodo=o.vigilia.between(a.data.iloc[first],a.data.iloc[last]).sum(),
                    validi=len(g),giorni=g.data.nunique(),strumenti=g.j.nunique(),previsto=g.previsto.mean(),osservato=g.osservato.mean(),
                    brier=((g.previsto-g.osservato)**2).mean(),brier_base=((g.base-g.osservato)**2).mean()))
    table=pd.DataFrame(all_scores);table=table.reindex(dates[(dates>=table.index.min())&(dates<=table.index.max())])
    table.to_csv(Q/f'giorni_{m}_attribuzione.csv')
    for block in (42,126):
        mu,se,l,u=boot(table.to_numpy(),block=block)
        for i,k in enumerate(all_scores):
            comp.append(dict(area=m,H=k[0],evento=k[1],base=k[2],nuovo=k[3],blocco=block,n=table[k].count(),guadagno=mu[i],inf=l[i],sup=u[i]))
    # Separare la causa prezzo dalla causa volume.
    e=np.load(f'sim8/{m}_mercato.npz')
    days=pd.DatetimeIndex(e['days']);op=e['op'];pc=e['pc'];ok=e['ok']&np.isfinite(pc)&(pc>0)
    jump=np.where(ok,(op>pc*1.02).astype(float),np.nan)
    f=pd.DataFrame(jump).rolling(63,min_periods=42).mean().shift().to_numpy()
    prior_orders=pd.read_parquet(Q/f'{m}_residui.parquet').query("obiettivo=='eseguito'")
    raw=market(m);hist=pd.DataFrame(raw['v']).rolling(20).median().shift().to_numpy()
    with np.errstate(divide='ignore',invalid='ignore'):
        cap=np.where(hist>0,np.minimum(1,raw['v']/hist),np.nan)
    cols={};ledger=[]
    for sc,g in old.groupby('scenario'):
        k=g.k.to_numpy(int);j=g.j.to_numpy(int)
        isbuy=(g.tipo=='acquisto').to_numpy()
        hit=(g.eseguito<1).to_numpy(float)
        _,pt=prior(k,isbuy.astype(int),hit,len(days),2)
        # Frequenza storica per tipo di ordine senza contrazione.
        counts=np.bincount(k*2+isbuy.astype(int),minlength=2*len(days)).reshape(-1,2)
        val=np.bincount(k*2+isbuy.astype(int),weights=hit,minlength=2*len(days)).reshape(-1,2)
        before=(counts.cumsum(0)-counts)[k,isbuy.astype(int)]
        pt=(val.cumsum(0)-val)[k,isbuy.astype(int)]/before.clip(1)
        px=np.where(isbuy,f[k,j],0.)
        x=g[['data','j','tipo']].assign(prezzo=px,per_tipo=pt,storia_tipo=before)
        a=prior_orders[prior_orders.scenario==sc].merge(x,on=['data','j','tipo'],validate='1:1')
        a=a[a.prezzo.notna()&(a.storia_tipo>0)].copy()
        a['unita']=1-(1-a.empirica)*(1-a.prezzo)
        a['evento']=(a.eseguito<1).astype(float)
        # Rifare la previsione su prefisso puro, lasciando fuori il giorno di esecuzione e tutti i successivi.
        for p0 in (0,len(a)//2,len(a)-1):
            order=a.iloc[p0];i=int(order.k);jj0=int(order.j)
            v=raw['v'][:i,jj0]
            prev=pd.Series(v).rolling(20).median().shift().to_numpy()
            with np.errstate(divide='ignore',invalid='ignore'):
                xhist=np.where(prev>0,np.minimum(v/prev,1),np.nan)[-63:]
            pred=np.nanmean(np.where(np.isfinite(xhist),np.floor(order.volume_precedente*(.1 if sc[0]=='c' else .01)*xhist)<abs(order.inviate),np.nan))
            np.testing.assert_allclose(order.empirica,pred)
            if order.tipo=='acquisto':np.testing.assert_allclose(order.prezzo,np.nanmean(jump[i-63:i,jj0]))
        for tag,z in [('tutte',a),('acquisto',a[a.tipo=='acquisto']),('vendita',a[a.tipo=='vendita'])]:
            for method in ('unita','empirica','fasce','per_tipo'):
                pm=z[method];y0=z.evento
                fills.append(dict(area=m,scenario=sc,metodo=method,ordini=tag,n=len(z),reali=y0.sum(),prezzo=z.no_prezzo.sum(),tasso=y0.mean(),
                       previsto=pm.mean(),brier=((y0-pm)**2).mean(),auc=roc_auc_score(y0,pm) if y0.nunique()==2 else np.nan))
                if tag=='tutte' and method!='unita':
                    cols[(sc,'eseguito',method)]=pd.DataFrame(dict(mese=a.data.dt.to_period('M'),delta=(y0-pm)**2-(y0-a.unita)**2))
        ledger.append(a)
    pd.concat(ledger).to_parquet(Q/f'{m}_attribuzione.parquet',index=False,compression='zstd')
    resample(cols,m,pd.period_range('2024-01',old.data.max().to_period('M'),freq='M'))
for m in ('TR','EU','USA'):
    test(m);print(m,'ok',flush=True)
for a,k in [(events,'estremi'),(comp,'bande_estremi'),(buys,'estremi_acquisti'),(fills,'prezzo'),(bands,'bande_prezzo'),(quality,'calibrazione')]:save(a,k)
