from base import *
periods={'2022-24':('2022','2025'),'2025-26':('2025','2027'),'2022':('2022','2023'),'2023':('2023','2024'),'2024':('2024','2025'),'2022-23':('2022','2024')}
def group(x,p):
    a,b=periods[p];return x[(x.mese>=a)&(x.mese<b)]
def ratio(x,d):
    return 100*np.sum(x)/np.sum(d) if np.sum(d)>1e-12 else np.nan
def risk(v,y,est):
    a=v[y].to_numpy();b=v['stima_'+est].to_numpy();c=v['base_'+est].to_numpy()
    mask=np.isfinite(a+b+c)
    if not mask.sum():return {}
    scale=100 if est=='quota' else 1
    a,b,c=[q[mask]*scale for q in (a,b,c)]
    def mse(u):return np.mean((u-a)**2)
    return {f'{est}_rmse':np.sqrt(mse(b)),f'{est}_base':np.sqrt(mse(c)),f'{est}_skill':100*(1-mse(b)/mse(c)) if mse(c)>0 else np.nan}
def main():
    x=pd.read_parquet(P/'esiti.parquet');s=[];v=[];meta=[]
    assert not x.duplicated(['area','gruppo','mese']).any() and len(x)==5394
    for (m,g),h in x.groupby(['area','gruppo']):
        assert len(h)==58 and (pd.to_datetime(h.ultima_uscita)<pd.to_datetime(h.chiusura)).all()
        for period in periods:
            t=group(h,period)
            tag=dict(area=m,gruppo=g,periodo=period)
            a=dict(**tag,mesi=len(t),min_n=t.n.min(),med_n=t.n.median(),n=t.n.sum(),entrati=t.acquistati.sum(),incompleti=t.incompleti.sum(),n_soglia=t.soglia.count(),k_min=t.K.min(),k_med=t.K.median(),k_max=t.K.max(),
                soglia_min=t.soglia.min(),soglia=t.soglia.median(),soglia_max=t.soglia.max(),durata=t.durata.median(),quota=100*t.quota.mean(),obbligate=(t.n==2).sum())
            for y,est in [('mediana','med'),('top','max'),('quota','quota'),('positiva','pos')]:a.update(risk(t,y,est))
            a.update(direzione=((t.stima_pos>=.5)==t.positiva).sum(),direzione_base=((t.base_pos>=.5)==t.positiva).sum())
            s.append(a)
            for k in ['R','S','P','M']:
                r=t[k].to_numpy();d=(t.top-t.media).to_numpy();gain=r-t.media.to_numpy()
                keep=np.argsort(gain)[:-3]
                ok=t[t[k+'_ok'].notna()&(t.eseguiti>2)].copy()
                v.append(dict(**tag,metodo=k,mesi=len(r),media=t.media.mean(),top=t.top.mean(),scelta=r.mean(),extra=gain.mean(),margine=d.mean(),cattura=ratio(gain,d),n_batte=(gain>1.e-10).sum(),
                    senza3=ratio(gain[keep],d[keep]),coppie_ok=len(ok),cattura_ok=ratio(ok[k]-ok.media_ok,ok.top_ok-ok.media_ok),
                    ic=t[k+'_ic'].mean(),percentile=100*t[k+'_percentile'].mean(),n_soglia=t.quota.count(),base=100*t.quota.mean(),hit=100*t[k+'_success'].mean(),
                    n_hit=round(t[k+'_success'].sum()*2),fra_due=int(t[k+'_identici'].sum()),delta_senza=(t[k]-t.S).mean(),delta_placebo=(t[k]-t.P).mean(),delta_mom=(t[k]-t.M).mean()))
    s=pd.DataFrame(s);v=pd.DataFrame(v)
    save(s[s.gruppo=='FULL'],'regimi');save(v[v.gruppo=='FULL'],'selezione')
    save(v[(v.metodo=='R')&(v.gruppo!='FULL')&v.periodo.isin(['2022-24','2025-26'])],'panieri')
    v.to_parquet(P/'dettaglio_selezione.parquet',index=False);s.to_parquet(P/'dettaglio_regimi.parquet',index=False)
    for (m,p),a in v[(v.metodo=='R')&(v.gruppo!='FULL')].groupby(['area','periodo']):
        b=s[(s.area==m)&(s.periodo==p)&(s.gruppo!='FULL')]
        assert len(b)==len(a)==30
        meta.append(dict(area=m,periodo=p,n=len(a),med=a.cattura.median(),minimo=a.cattura.min(),massimo=a.cattura.max(),positive=(a.cattura>0).sum(),positive_senza3=(a.senza3>0).sum(),hit_maggiore=(a.hit>a.base).sum(),
            ic_pos=(a.ic>0).sum(),effetto_regime=(a.delta_senza>0).sum(),meglio_mom=(a.delta_mom>0).sum(),mediana_skill=(b.med_skill>0).sum(),quota_skill=(b.quota_skill>0).sum(),max_skill=(b.max_skill>0).sum()))
    save(meta,'meta')
    ci=[]
    for p in ['2022-24','2025-26']:
        b=group(x[x.gruppo=='FULL'],p)
        def arr(k):return b.pivot(index='mese',columns='area',values=k)[AREAS].to_numpy()
        N=len(b)//3
        measures={
          'cattura':(arr('R')-arr('media'),arr('top')-arr('media'),100),
          'extra':(arr('R')-arr('media'),None,1),
          'ic':(arr('R_ic'),None,1),
          'vantaggio_stati':(arr('R')-arr('S'),None,1),
          'vantaggio_forza':(arr('R')-arr('M'),None,1),
          'vantaggio_placebo':(arr('R')-arr('P'),None,1),
          'hit':(arr('R_success')-arr('quota'),None,100)}
        for y,est in [('mediana','med'),('top','max'),('quota','quota'),('positiva','pos')]:
            e=(arr(y)-arr('base_'+est))**2;f=(arr(y)-arr('stima_'+est))**2
            measures['skill_'+est]=(e-f,e,100)
        for l in [3,6]:
            rng=np.random.default_rng(20270101+l);ix=((rng.integers(N,size=(4999,(N+l-1)//l,1))+np.arange(l))%N).reshape(4999,-1)[:,:N]
            for k,(a,c,factor) in measures.items():
                u=np.ones_like(a) if c is None else c
                mask=np.isfinite(a+u);a=np.where(mask,a,0.);u=np.where(mask,u,0.)
                cen=factor*a.sum(0)/u.sum(0);v1=u[ix].sum(1);valid=(v1>0).all(1)
                draws=factor*a[ix].sum(1)[valid]/v1[valid]
                se=draws.std(0,ddof=1)
                mult=np.quantile((abs(draws-cen)/np.maximum(se,1.e-12)).max(1),.95)
                for i,m in enumerate(AREAS):
                    ci.append(dict(area=m,periodo=p,metrica=k,blocco=l,n=len(draws),stima=cen[i],inf=cen[i]-se[i]*mult,sup=cen[i]+se[i]*mult))
    save(ci,'intervalli')
if __name__=='__main__':main()
