from dati import market,flagship
from modello import *
from scipy.stats import binomtest
from valuta import save,signals,boot
assert __debug__
def misura(m,excl):
    d=market(m);dates=d['days'];ul=d['ul'];v=d['v']
    adv=pd.DataFrame(np.where(v>0,v*d['c'],0.)).rolling(21).mean().shift().to_numpy()
    med=pd.DataFrame(v).rolling(20).median().shift().to_numpy()
    u=flagship(adv,(adv>=1e6)&(med>0),pd.factorize(ul.gruppo17)[0])
    if excl:u[:,d['other']]=False
    label='esclusi_comuni' if excl else 'primario'
    with np.errstate(divide='ignore',invalid='ignore'):
        cap=np.where(med>0,np.minimum(v/med,1.),np.nan)
    f0=pd.DataFrame(cap).rolling(63,min_periods=42).mean().shift().to_numpy()
    ok=u&np.isfinite(cap)&np.isfinite(f0)
    # La maschera non richiede volume positivo nella data di valutazione.
    assert np.array_equal(ok,u&np.isfinite(f0))
    fest=pd.read_csv(P/'giorni_festivi.csv')
    date=pd.DatetimeIndex(fest[(fest.area==m)&(fest.insieme=='primario')&(fest.misura=='volume')].data)
    ind=dates.get_indexer(date);assert np.all(ind>=0)
    err=np.nanmean(np.where(ok[ind],cap[ind]-f0[ind],np.nan),axis=1)
    # Ogni previsione usa solo festività anteriori di almeno cinque sedute.
    for typ,indices in [('festivo',ind),('placebo',dates.get_indexer(date-pd.Timedelta(days=7)))]:
        for i in indices:
            if i<0 or dates[i].year<2024 or ok[i].sum()<10:continue
            if typ=='placebo' and i in ind:continue
            use=(ind<=i-5)&np.isfinite(err)
            if use.sum()<12:continue
            assert np.max(ind[use])<=i-5
            v0=ok[i];delta=err[use].mean()
            y=cap[i,v0];base=f0[i,v0];cal=np.clip(base+delta,0,1)
            rec=dict(area=m,insieme=label,gruppo=typ,data=dates[i].date(),n=len(y),eventi=use.sum(),
                     ultimo=dates[ind[use].max()].date(),correzione=delta,reale=y.mean(),base=base.mean(),proposta=cal.mean())
            for key,est in [('semplice',np.ones(len(y))),('base',base),('calendario',cal)]:
                rec['mse_'+key]=np.mean((est-y)**2)
                rec['mae_'+key]=abs(est.mean()-y.mean())
            rows.append(rec)
            if not excl and typ=='festivo':
                r=req.loc[(req.k==i)&(req.area==m)]
                for sc,t in r.groupby('scenario'):
                    j=t.j.to_numpy(int)
                    valid=np.isfinite(f0[i,j])&np.isfinite(cap[i,j])
                    jj=j[valid]
                    z=f0[i,jj];out=cap[i,jj];alt=np.clip(z+delta,0,1)
                    orders.append(dict(area=m,scenario=sc,data=dates[i].date(),richieste=len(j),usabili=len(jj),
                     non_complete=int((t.quote_non_eseguite>0).sum()),mse_base=np.sum((z-out)**2),mse_calendario=np.sum((alt-out)**2)))
req=pd.read_csv('fonte/privati/richieste_sintetiche.csv')
req=req[(req.regola=='Z')&(req.inviate!=0)&(req.tipo!='stop')]
rows=[];orders=[];res=[]
for m,x in [('TR',False),('TR',True),('EU',False)]:misura(m,x)
save(rows,'calendario_date')
for key,g in pd.DataFrame(rows).groupby(['area','insieme','gruppo']):
    n=len(g);rng=np.random.default_rng(31122026)
    diff=(g.mse_base-g.mse_calendario).to_numpy()
    boot0=diff[rng.integers(0,n,(9999,n))].mean(1)
    a,b=np.quantile(boot0,[.025,.975])
    res.append(dict(zip(['area','insieme','giorno'],key))|dict(n=n,min_storia=g.eventi.min(),ridotti=sum(diff>0),
        media_reale=g.reale.mean(),media_base=g.base.mean(),media_calendario=g.proposta.mean(),
        rmse_mediana=np.sqrt(g.mse_semplice.mean()),rmse_base=np.sqrt(g.mse_base.mean()),rmse_nuovo=np.sqrt(g.mse_calendario.mean()),
        miglioramento_mse=100*(1-g.mse_calendario.mean()/g.mse_base.mean()),delta_mse=diff.mean(),inf=a,sup=b,
        p_segno=binomtest(int((diff>0).sum()),n).pvalue,mae_base=g.mae_base.mean(),mae_nuovo=g.mae_calendario.mean()))
save(res,'calendario_esito')
s=pd.DataFrame(orders).groupby(['area','scenario']).agg(date=('data','nunique'),richieste=('richieste','sum'),
 usabili=('usabili','sum'),incomplete=('non_complete','sum'),base=('mse_base','sum'),calendario=('mse_calendario','sum')).reset_index()
s['base']=np.sqrt(s.base/s.usabili);s['calendario']=np.sqrt(s.calendario/s.usabili);save(s,'calendario_ordini')
print(pd.DataFrame(res)[['area','insieme','giorno','n','ridotti','miglioramento_mse','inf','sup']].to_string(index=False),flush=True)
rows=[];checks=[]
for m in ('TR','EU','USA'):
    d=signals(m);d=d[d.ammesso].copy()
    # Preselezione fissa al primo giorno del 2024 in cui i modelli sono disponibili.
    ids=d[d.data>=pd.Timestamp('2024-01-01')].t.min()
    fixed=d.loc[d.t==ids,'j'].unique()
    for sub,y0 in [('tutte',d),('rosa_2024',d[d.j.isin(fixed)&(d.t>=ids)])]:
        daily=y0[['t','data']].drop_duplicates().sort_values('t').set_index('t').data
        gg=y0.pivot(index='t',columns='j',values=['F','B','M','gap','y5','y21'])
        arr={k:gg[k].to_numpy() for k in ['F','B','M','gap','y5','y21']}
        for period,mask in [('totale',daily.dt.year>0),('prima',daily<'2025-12-01'),('dopo',daily>='2025-12-01')]:
            t=mask.to_numpy();a=arr['F'][t];g=arr['gap'][t]
            valid=np.isfinite(a)&np.isfinite(g);valid&=(valid.sum(1)>=10)[:,None]
            ic=corr(a,g,valid)
            b=np.where(valid,abs(arr['B'][t]-g),np.nan);f=np.where(valid,abs(a-g),np.nan)
            diff=np.nanmean(b-f,1)*1e4
            checks.append(dict(area=m,insieme=sub,periodo=period,date=np.isfinite(ic).sum(),ic=np.nanmean(ic),
                mae_ridotta_pb=np.nanmean(diff),calo_mae_pct=100*np.nanmean(diff)/(np.nanmean(np.nanmean(b,1))*1e4)))
            for h in (5,21):
                y=arr['y'+str(h)][t]
                v=valid&np.isfinite(y)
                pre=corr(a,(1+g)*(1+y)-1,v);post=corr(a,y,v)
                rows.append(dict(area=m,insieme=sub,periodo=period,orizzonte=h,date=np.isfinite(post).sum(),
                    ic_incluso_gap=np.nanmean(pre),ic_operabile=np.nanmean(post),delta=np.nanmean(pre-post)))
save(rows,'effetto_salto');save(checks,'orari')
print(s.to_string(index=False))
