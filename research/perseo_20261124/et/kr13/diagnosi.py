from riepilogo import A, O, D, np, pd, comp, save
def ba(x,y):
    use=np.isfinite(x)&np.isfinite(y)&(y!=0)
    x=x[use];y=y[use];hit=.5*(1+np.sign(x)*np.sign(y))
    return dict(n=len(x),su=int((y>0).sum()),giu=int((y<0).sum()),veri_ribassi=int(((x<0)&(y<0)).sum()),
        falsi_allarmi=int(((x<0)&(y>0)).sum()),mancati=int(((x>=0)&(y<0)).sum()),
        BA_pct=50*(hit[y>0].mean()+hit[y<0].mean()),semplice_pct=100*hit.mean())
def main():
    c=pd.read_csv(D/'calendario.csv');p=pd.read_csv(D/'origini.csv',parse_dates=['data'])
    a=pd.read_csv(O/'conti.csv');q=pd.read_csv(O/'mesi.csv');r=pd.read_csv(O/'traslazioni.csv')
    sign=[];tests=[];detail=[];bands=[];contrib=[]
    months=sorted(q.mese.unique());assert len(months)==28
    spread=[];contrasts=[]
    for m in A:
        raw=pd.read_parquet(D/(m+'_nav.parquet'))
        base=raw.query("base=='Z' and scenario=='c1' and regola=='Base'").sort_values('data')
        d=pd.DatetimeIndex(base.data);nav=base.nav.to_numpy()
        u=p[(p.area==m)&(p.data<'2026-10-01')];h=d.get_indexer(u.data);assert h.min()>=0 and h.max()+22<len(d)
        f=c[c.area==m].sort_values('mese')
        nav2=nav[d.get_indexer(pd.to_datetime(f.prima))]
        rt=nav[d.get_indexer(pd.to_datetime(f.fine))]/nav2-1
        for t,table,y in [('21_sedute',u,nav[h+22]/nav[h+1]-1),('mensile',f,rt)]:
            for k in ['K','REV','KA','KB']:
                sign.append(dict(area=m,periodo=t,segnale=k,**ba(table[k].to_numpy(),y)))
        for b in ['Z','I150']:
            shifts=r[(r.area==m)&(r.base==b)].sort_values('scarto')
            for sc in ['c1','c2','s1','s2']:
                sel=(a.area==m)&(a.base==b)&(a.scenario==sc)
                results=a[sel].set_index('regola')
                x=results.loc['K75'];z=results.loc['Base']
                data=q[(q.area==m)&(q.base==b)&(q.scenario==sc)]
                mat=data.pivot(index='mese',columns='regola',values='r_pct').sort_index()
                assert list(mat.index)==months
                mask=mat.index.isin(data[data.forte==1].mese)
                L=np.log1p(mat/100)
                delta=L.K75-L.Base
                top=mat.index.isin(data[data.top3==1].mese)
                red=f.K.to_numpy()<0
                arg='forti_pct' if sum(mask) else 'top3_pct'
                cond=(x.saldo_eur>z.saldo_eur and x.ordinari_pct>z.ordinari_pct and x.dd_pct>=z.dd_pct and x[arg]>=z[arg])
                tag=dict(area=m,base=b,scenario=sc)
                tests.append(dict(**tag,delta_eur=x.saldo_eur-z.saldo_eur,delta_dd_pp=x.dd_pct-z.dd_pct,delta_ordinari_pp=x.ordinari_pct-z.ordinari_pct,
                    delta_forti_pp=x.forti_pct-z.forti_pct,delta_migliori_pp=x.top3_pct-z.top3_pct,rispetta=bool(cond),
                    contro_inv_eur=x.saldo_eur-results.loc['Inv75'].saldo_eur,contro_media_eur=x.saldo_eur-results.loc['Media'].saldo_eur,
                    contro_fisso_eur=x.saldo_eur-results.loc['Fisso'].saldo_eur,dopo_pp=x.dopo_pct-z.dopo_pct))
                if sc!='c1':continue
                for compa in ['Base','Inv75','Media']:
                    contrasts.append(dict(area=m,base=b,contro=compa))
                    spread.append((L.K75-L[compa]).to_numpy()*1e4)
                # Reconciliation in log space including path dependence outside reduced months.
                np.testing.assert_allclose(delta.sum(),np.log(x.saldo_eur/z.saldo_eur),atol=1e-9)
                neg=(mat.Base.to_numpy()<0)
                detail.append(dict(area=m,base=b,mesi=len(mat),validi=int((f.n>0).sum()),ridotti=red.sum(),
                    tagli_forti=(mask&red).sum(),n_forti=mask.sum(),tagli_top3=(top&red).sum(),
                    tagli_negativi=(neg&red).sum(),tagli_positivi=(~neg&red).sum(),
                    mesi_disc=(np.sign(f.KA)!=np.sign(f.KB))[f.n>0].sum(),
                    vantaggio_nei_tagli_log_pb=1e4*delta[red].sum(),fuori_tagli_log_pb=1e4*delta[~red].sum(),
                    rango=int(1+(shifts.saldo_eur.iloc[1:]>shifts.saldo_eur.iloc[0]).sum()),n_fasi=len(shifts),
                    mediana_fasi=shifts.saldo_eur.iloc[1:].median(),peggiore=delta.idxmin(),migliore=delta.idxmax(),
                    senza_peggiore_rel_pct=comp(delta.drop(delta.idxmin())),senza_migliore_rel_pct=comp(delta.drop(delta.idxmax())),
                    senza_tre_migliori_rel_pct=comp(delta.drop(delta.nlargest(3).index))))
                for i,month in enumerate(months):
                    contrib.append(dict(area=m,base=b,mese=month,taglio=int(red[i]),forte=int(mask[i]),top3=int(top[i]),
                        base_pct=mat.Base.iloc[i],K75_pct=mat.K75.iloc[i],delta_log_pb=delta.iloc[i]*1e4))
    # Common calendar blocks for all three regions, both accounts, and all three comparators.
    x=np.array(spread).T;assert x.shape==(28,18)
    n=len(x);mu=x.mean(0)
    for block in (2,4):
        g=np.random.default_rng(20270113+block)
        idx=(g.integers(0,n,(9999,n//block,1))+np.arange(block))%n
        boot=x[idx.reshape(len(idx),-1)].mean(axis=1)
        se=boot.std(0,ddof=1);assert (se>0).all()
        mx=np.max(abs((boot-mu)/se),axis=1)
        critical=np.quantile(mx,.95,method='higher')
        for i,k in enumerate(contrasts):
            bands.append(dict(**k,blocco=block,n=n,delta_log_pb=mu[i],low=mu[i]-critical*se[i],high=mu[i]+critical*se[i],
                p_maxT=(1+(mx>=abs(mu[i]/se[i])).sum())/10000))
    for rows,name in [(tests,'criteri'),(bands,'intervalli'),(sign,'direzione'),(detail,'stabilita'),(contrib,'attribuzione')]:
        save(rows,name)
    print(pd.DataFrame(sign).query("segnale in ['K','REV']").round(2).to_string(index=False))
    print(pd.DataFrame(tests).query("base=='Z'").round(2).to_string(index=False))
    print(pd.DataFrame(detail).round(2).to_string(index=False))
    print('positive',sum(t['rispetta'] for t in tests),'saldi migliori',sum(t['delta_eur']>0 for t in tests),'bande positive',sum(k['low']>0 for k in bands))
if __name__=='__main__':main()
