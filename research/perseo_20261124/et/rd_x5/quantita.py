from base import *
assert (P/'rumore.ok').exists() and (P/'replica.ok').exists()
req=pd.read_csv('fonte/privati/richieste_sintetiche.csv',parse_dates=['data','piano'])
req=req[(req.regola=='Z')&(req.inviate!=0)&(req.tipo!='stop')].copy()
assert not req.duplicated(['area','scenario','k','j']).any()
cal=pd.read_csv('out/calendario_date.csv',parse_dates=['data','ultimo'])
cal=cal[(cal.insieme=='primario')&(cal.gruppo=='festivo')]
log=[];tail=[];summary=[];ablation=[]
for m in ('TR','EU','USA'):
    d=loadarea(m)
    with np.load(f'sim8/{m}_mercato.npz') as z:
        idx=pd.DatetimeIndex(z['days']);ix=d['days'].get_indexer(idx)
        assert np.all(ix>=0)
        e={k:z[k] for k in ('ok','op','pc','med','vol')}
    t=req[req.area==m].copy();k=t.k.to_numpy(int);j=t.j.to_numpy(int)
    np.testing.assert_array_equal(idx[k],t.data)
    np.testing.assert_array_equal(t.volume_precedente,e['med'][k,j])
    np.testing.assert_allclose(t.volume_seduta,e['vol'][k,j],equal_nan=True)
    t['vigilia']=idx[k-1]
    # Separare il limite fisico, calcolato a posteriori, dal prezzo limite degli acquisti.
    rate=np.where(t.scenario.str.startswith('c'),.1,.01);sent=abs(t.inviate.to_numpy())
    executed=abs(t.qty.to_numpy());med=e['med'][k,j]
    phys=np.minimum(sent,np.floor(rate*np.nan_to_num(e['vol'][k,j]).clip(min=0)))
    assert np.all(sent<=np.floor(rate*med)) and np.all(executed<=phys)
    price_block=(t.tipo=='acquisto').to_numpy()&(e['op'][k,j]>e['pc'][k,j]*1.02)&e['ok'][k,j]
    t['no_prezzo']=price_block;t['no_barra']=~e['ok'][k,j]
    t['fisico']=phys/sent;t['eseguito']=executed/sent
    # Volume su X3 con filtro OHLC. Mediana e capienza del motore restano congelate.
    from dati import market
    raw=market(m);v=raw['v'];hist=pd.DataFrame(v).rolling(20).median().shift().to_numpy()
    with np.errstate(divide='ignore',invalid='ignore'):
        cap=np.where(hist>0,np.minimum(v/hist,1.),np.nan)
    f0=pd.DataFrame(cap).rolling(63,min_periods=42).mean().shift().to_numpy()
    for cut in (idx.searchsorted('2024-01-02'),idx.searchsorted('2026-01-02')):
        check=pd.DataFrame(cap[cut-63:cut]).mean().to_numpy()
        np.testing.assert_allclose(check[np.isfinite(f0[cut])],f0[cut,np.isfinite(f0[cut])],atol=1.e-11)
    correction=cal[cal.area==m].set_index('data')
    assert (correction.eventi>=12).all()
    if len(correction):
        assert (idx.get_indexer(correction.index)-idx.get_indexer(correction.ultimo)>=5).all()
    delta=t.data.map(correction.correzione)
    t['festa']=delta.notna();t['delta']=delta.fillna(0.)
    t['osservato63']=np.isfinite(f0[k,j]);t['rapporto']=sent/(med*rate)
    for model,fr in [('mediana',np.ones(len(t))),('storico',f0[k,j]),('calendario',np.clip(f0[k,j]+t.delta.to_numpy(),0,1))]:
        t[model]=np.minimum(sent,np.floor(rate*med*fr))/sent
    t.to_parquet(Q/f'{m}_quantita.parquet',index=False,compression='zstd')
    for sc,g in t.groupby('scenario'):
        for h in (5,21):
            lab=pd.read_parquet(Q/f'{m}_code_{h}.parquet').rename(columns={'data':'vigilia'})
            buys=g[g.tipo=='acquisto'].merge(lab[['vigilia','j','coda','n','osservabile','ultimo','primo','esito','centro']],how='left',on=['vigilia','j'],validate='1:1')
            has=buys.n>=10
            a=buys[has&buys.osservabile.eq(True)]
            for c in ('deboli','centro','forti'):
                b=a[a.coda==c]
                tail.append(dict(area=m,scenario=sc,H=h,coda=c,acquisti=len(buys),coperti=has.sum(),valutabili=len(a),richieste=len(b),giorni=b.data.nunique(),
                          strumenti=b.j.nunique(),eseguite=(b.qty>0).sum(),ultimo=b.ultimo.sum(),primo=b.primo.sum(),
                          scarto_pb=(b.esito-b.centro).mean()*10000))
        sel=g[(g.data.dt.year>=2024)&g.osservato63]
        for tag,a in [('tutte',sel),('festa',sel[sel.festa]),('altre',sel[~sel.festa])]:
            if not len(a):continue
            for key in ['fisico','eseguito']:
                for model in ['mediana','storico','calendario']:
                    fail=a[key]<1;alert=a[model]<1
                    err=abs(a[model]-a[key]);full=abs(a.mediana-a[key])
                    gain=(full-err)
                    ty=gain.groupby(a.data).sum().to_numpy()
                    summary.append(dict(area=m,scenario=sc,periodo=tag,obiettivo=key,modello=model,
                       registro_2024=(g.data.dt.year>=2024).sum(),ordini=len(a),giorni=a.data.nunique(),errori_prezzo=a.no_prezzo.sum(),senza_barra=a.no_barra.sum(),
                       incompleti=fail.sum(),allarmi=alert.sum(),rilevati=(alert&fail).sum(),falsi=(alert&~fail).sum(),persi=(~alert&fail).sum(),
                       mae=100*err.mean(),mae_data=100*err.groupby(a.data).mean().mean(),bias=100*(a[model]-a[key]).mean(),
                       guadagno_pp=100*gain.mean(),senza3_pp=100*np.sort(ty)[:-3].sum()/len(a) if len(ty)>3 else np.nan))
        for key in ('fisico','eseguito'):
            v=abs(sel.storico-sel[key])-abs(sel.calendario-sel[key]);event=sel[sel.festa]
            ablation.append(dict(area=m,scenario=sc,obiettivo=key,n=len(sel),feste=len(event),variate=(sel.storico!=sel.calendario).sum(),
                    migliori=(v>0).sum(),peggiori=(v<0).sum(),incremento_pp=100*v.mean(),solo_feste_pp=100*v.loc[event.index].mean()))
save(tail,'acquisti');save(summary,'ordini');save(ablation,'incremento_calendario')
