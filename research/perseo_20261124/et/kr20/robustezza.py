from raccolta import *
def main():
    a=loadall('conti');q=loadall('mesi')
    assert len(a)==37*3*8 and len(q)==len(a)*22
    check=pd.read_csv(O/'traslazioni.csv');strength=[];gains=[];v=[]
    controls=['Base','K75','Diretto','SoloF','VetoF','InversioneF','Anomalia5','Veto','VetoF5','SegnoF','FrequenzaF','Principale']
    save(a[a.regola.isin(controls)][['area','base','scenario','regola','interventi','saldo_eur','dd_pct','stallo_max','ordinari_pct','forti_pct','forti_inferiori','top3_pct','oltre5_pct','supera']],'sintesi')
    for m in AREAS:
        u=a[a.area==m]
        for k,r in u.groupby('regola'):
            c=check[(check.area==m)&(check.regola==k)]
            sh=c[c.spostamento>=0].sort_values('spostamento')
            orig=r[(r.scenario=='c1')&(r.base=='Z')].iloc[0]
            if len(sh):assert abs(orig.saldo_eur-sh.saldo_eur.iloc[0])<1e-6
            strength.append(dict(area=m,regola=k,interventi=orig.interventi,successi=r.supera.sum(),migliora_saldo=(r.dif_saldo_eur>1e-6).sum(),
             migliora_ord=(r.dif_ordinari_pct>1e-8).sum(),protegge=(r.dif_dd_pct>1e-8).sum(),
             tutela_forti=(r.dif_forti_pct>=-1.e-8).sum() if orig.n_forti else np.nan,
             tutela_top3=(r.dif_top3_pct>=-1.e-8).sum(),migliora_dopo=(r.dif_dopo_pct>1e-8).sum(),
             delta_min=r.dif_saldo_eur.min(),delta_max=r.dif_saldo_eur.max(),
             rango=1+(sh.saldo_eur>orig.saldo_eur+1e-6).sum() if len(sh) else np.nan,n_trasl=len(sh),
             mediana_trasl=sh.saldo_eur.iloc[1:].median() if len(sh) else np.nan))
        t=q[(q.area==m)&(q.base=='Z')&(q.scenario=='c1')]
        mat=t.pivot(index='mese',columns='regola',values='r_pct').sort_index()
        assert len(mat)==22
        for k in mat.columns:
            if k=='Base':continue
            groups=['Base']
            if k=='VetoF':groups+=['SoloF','SegnoF','FrequenzaF','InversioneF','Diretto']
            if k=='Principale':groups+=['Storico']
            if k=='Relativo':groups+=['StoricoRel']
            for ctrl in groups:
                gains.append(dict(area=m,regola=k,riferimento=ctrl))
                v.append(1e4*(np.log1p(mat[k]/100)-np.log1p(mat[ctrl]/100)).to_numpy())
    save(strength,'robustezza')
    x=np.array(v).T;n=len(x);mu=x.mean(0)
    bands=[]
    for block in (2,4):
        g=np.random.default_rng(20270120+block)
        idx=(g.integers(0,n,(9999,(n+block-1)//block,1))+np.arange(block))%n
        boot=x[idx.reshape(len(idx),-1)[:,:n]].mean(axis=1)
        se=boot.std(0,ddof=1);ok=se>1.e-8
        mx=np.max(abs((boot[:,ok]-mu[ok])/se[ok]),axis=1)
        critical=np.quantile(mx,.95,method='higher')
        for i,k in enumerate(gains):
            bands.append(dict(**k,blocco=block,n=n,delta_log_pb=mu[i],variabile=bool(ok[i]),
                low=mu[i]-critical*se[i] if ok[i] else np.nan,high=mu[i]+critical*se[i] if ok[i] else np.nan,
                p_maxT=(1+(mx>=abs(mu[i]/se[i])).sum())/10000 if ok[i] else np.nan))
    save(bands,'intervalli')
    b=pd.DataFrame(bands)
    print(b.query("area=='TR' and regola=='VetoF'").round(2).to_string(index=False))
    print('positive',sum(b.low>0), 'total',len(gains),'variabili',ok.sum())
    print(pd.DataFrame(strength).query("regola in ['VetoF','InversioneF','Anomalia5','Diretto']").round(3).to_string(index=False))
    # Reconciliation of differences through the October opening, before final month.
    ex=[]
    for m in AREAS:
        nv=navs(m,'Z','c1')
        assert len(nv.columns)==37
        ix=nv.index.searchsorted('2026-10-01')
        for k in controls:
            h=nv[k];t=nv.Base
            v=a[(a.area==m)&(a.base=='Z')&(a.scenario=='c1')&(a.regola==k)].iloc[0]
            assert abs(v.saldo_eur-h.iloc[-1])<1e-6
            ex.append(dict(area=m,regola=k,al_primo_ottobre=h.iloc[ix],delta_ottobre=h.iloc[ix]-t.iloc[ix],
                delta_fine=h.iloc[-1]-t.iloc[-1],anno25=v.dif_anno25_pct,anno26=v.dif_anno26_pct,
                commissioni=v.costi_eur,delta_commissioni=v.costi_eur-a.query("area==@m and base=='Z' and scenario=='c1' and regola=='Base'").costi_eur.iloc[0]))
    save(ex,'limite')
    cc=pd.read_parquet(D/'decisioni.parquet')
    f=pd.read_csv(D/'segnali_e.csv')
    s=pd.read_csv(D/'azioni_e.csv')
    b=cc[['area','mese','segnale','D_P','D_A','D_L','D_G','D_H','esito_mese']].merge(f[['area','mese','rialzi_tc']],on=['area','mese']).merge(s[['area','mese','VetoF']],on=['area','mese'])
    mns=q.query("base=='Z' and scenario=='c1' and regola=='VetoF'")[['area','mese','r_pct','delta_log_pb','forte']]
    b=b.merge(mns,on=['area','mese'])
    assert len(b)==66
    b.to_csv(D/'audit_segnali.csv',index=False)
    print(b[b.VetoF].round(5).to_string(index=False))
    print(pd.DataFrame(ex).query("area=='TR' and regola in ['Base','VetoF','InversioneF']").round(2).to_string(index=False))
if __name__=='__main__':main()
