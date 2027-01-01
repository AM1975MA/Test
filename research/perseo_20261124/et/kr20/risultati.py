from stima import D,O,AREAS,save,np,pd
def comp(r):return 100*np.expm1(r.sum()) if len(r) else np.nan
def main(suf=''):
    t=pd.read_csv(O/('esecuzione'+suf+'.csv'))
    rules=pd.read_csv(D/('azioni'+suf+'.csv'))
    tab=[];months=[]
    for m in AREAS:
        u=pd.read_parquet(D/(m+'_nav'+suf+'.parquet'))
        data=u.pivot(index='data',columns=['base','scenario','regola'],values='nav')
        d=data.index;mo=np.flatnonzero(~d.to_period('M').duplicated())
        assert len(mo)==23 and mo[-1]==len(d)-1
        zret=np.diff(np.log(data['Z','c1','Base'].to_numpy()[mo]))
        np.testing.assert_allclose(np.expm1(zret),pd.read_parquet(D/'mesi.parquet').query("area==@m").esito_mese)
        strong=zret>=np.log(1.1);plus=zret>=np.log(1.05);top=np.isin(np.arange(len(zret)),np.argsort(zret)[-3:])
        f=rules[rules.area==m].sort_values('mese')
        cal=f.mese.to_numpy()
        assert np.array_equal(cal,d[mo[:-1]].strftime('%Y-%m'))
        for a in t[t.area==m].itertuples():
            y=data[a.base,a.scenario,a.percorso].to_numpy()
            b=data[a.base,a.scenario,'Base'].to_numpy()
            assert np.isclose(y[-1],a.saldo_eur) and np.isclose(y[0],a.inizio_eur)
            r=np.diff(np.log(y[mo]));diff=r-np.diff(np.log(b[mo]))
            assert np.isclose(np.expm1(diff.sum()),y[-1]/b[-1]-1)
            key=dict(area=m,base=a.base,scenario=a.scenario,regola=a.regola)
            red=f[a.regola].to_numpy(bool)
            months.extend(dict(**key,mese=cal[i],forte=int(strong[i]),top3=int(top[i]),piu5=int(plus[i]),taglio=int(red[i]),r_pct=100*np.expm1(v),delta_log_pb=1e4*diff[i]) for i,v in enumerate(r))
            peak=np.maximum.accumulate(y)
            stall=np.arange(len(y))-np.maximum.accumulate(np.where(y>=peak,np.arange(len(y)),0))
            daily=np.diff(y)/y[:-1]
            tab.append(dict(**key,totale_pct=comp(r),cagr_pct=100*np.expm1(r.sum()*365.2425/(d[-1]-d[0]).days),
              dd_pct=100*(y/peak-1).min(),stallo_max=stall.max(),stallo63=(stall>=63).sum(),
              n_forti=strong.sum(),forti_pct=comp(r[strong]),n_ord=(~strong).sum(),ordinari_pct=comp(r[~strong]),top3_pct=comp(r[top]),
              n_5=plus.sum(),oltre5_pct=comp(r[plus]),tagli_forti=(red&strong).sum(),tagli_top3=(red&top).sum(),
              forti_inferiori=(strong&(diff<-1e-10)).sum(),tagli_perdite=(red&(zret<0)).sum(),
              vol_pct=100*daily.std(ddof=1)*np.sqrt(252),sharpe=daily.mean()/daily.std(ddof=1)*np.sqrt(252),
              dopo_pct=comp(r[cal>='2025-12']),anno25_pct=comp(r[cal<'2026-01']),anno26_pct=comp(r[cal>='2026-01'])))
    a=pd.DataFrame(tab).merge(t,on=['area','base','scenario','regola'],validate='one_to_one')
    assert len(months)==len(a)*22
    ref=a[a.regola=='Base'].set_index(['area','base','scenario'])
    for k in ['saldo_eur','dd_pct','ordinari_pct','forti_pct','top3_pct','dopo_pct','anno25_pct','anno26_pct']:
        a['dif_'+k]=a[k]-ref[k].reindex(pd.MultiIndex.from_frame(a[['area','base','scenario']])).to_numpy()
    a['supera']=(a.interventi>0)&(a.dif_saldo_eur>1e-6)&(a.dif_ordinari_pct>1e-8)&(a.dif_dd_pct>=-1e-8)&(np.where(a.n_forti>0,a.dif_forti_pct,a.dif_top3_pct)>=-1e-8)
    save(a,'conti'+suf);save(months,'mesi'+suf)
    v=a.query("base=='Z' and scenario=='c1' and (regola==percorso or regola in ['Principale','Relativo'])")
    print(v[['area','regola','interventi','saldo_eur','dd_pct','ordinari_pct','forti_pct','top3_pct','forti_inferiori','supera']].round(2).to_string(index=False))
    print(a.groupby('regola').supera.sum().to_dict())
if __name__=='__main__':
    import sys
    main(sys.argv[1] if len(sys.argv)>1 else '')
