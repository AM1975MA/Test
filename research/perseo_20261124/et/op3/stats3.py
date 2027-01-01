from common3 import *
periods={'2022-24':('2022','2025'),'2025-26':('2025','2027'),'2022':('2022','2023'),'2023':('2023','2024'),'2024':('2024','2025'),'2022-23':('2022','2024')}
def group(x,p):
    a,b=periods[p];return x[(x.mese>=a)&(x.mese<b)]
def relative(r,z):return 100*np.expm1((np.log1p(r/100)-np.log1p(z/100)).sum())
def stats():
    x=pd.read_parquet(D/'mensili.parquet')
    cal=pd.read_parquet(D/'date.parquet')
    tot=pd.read_parquet(D/'percorsi.parquet')
    assert len(x)==93*15*58
    a=x.pivot(index=['area','gruppo','sc','mese'],columns='metodo',values='r').reset_index()
    a=a.merge(cal[['area','gruppo','mese','ordinario','stallo','sotto','Z']].rename(columns={'Z':'originale'}),on=['area','gruppo','mese'],validate='many_to_one')
    np.testing.assert_array_equal(a[a.sc=='c1'].Z,a[a.sc=='c1'].originale)
    for k in ['target','raggiunti','mediadet','punta','ordini','costi','esposto','stop']:
        a[k]=x[x.metodo=='AK'].set_index(['area','gruppo','sc','mese'])[k].reindex(pd.MultiIndex.from_frame(a[['area','gruppo','sc','mese']])).to_numpy()
    a.to_parquet(D/'confronti_mese.parquet',index=False)
    save3(a[(a.gruppo=='FULL')&(a.sc=='c1')],'mese')
    rows=[];cost=[]
    controls=[('AK','Z'),('A2','Z'),('AK','A2'),('AKr','A2r'),('AI','AK'),('RK','Z'),('R2eq','Z'),('RK','R2eq'),('MK','Z'),('AK','RK'),('AI','Z')]
    for (m,g,s),arr in a.groupby(['area','gruppo','sc']):
        assert len(arr)==58
        for period in periods:
            if g!='FULL' and period not in ['2022-24','2025-26']:continue
            u=group(arr,period)
            v=u[u.stallo==1]
            cost.append(dict(area=m,gruppo=g,sc=s,periodo=period,n=len(v),target=v.target.mean(),raggiunti=v.raggiunti.mean(),detenuti=v.mediadet.mean(),tutti=(v.raggiunti==v.target).sum(),simultanei=(v.punta==v.target).sum(),ordini=v.ordini.sum(),costi=v.costi.sum(),stop=v.stop.sum(),esposto=v.esposto.mean()))
            if len(v):assert (v.target>=v.raggiunti).all() and (v.raggiunti>=v.punta).all()
            selection={'stallo':u.stallo==1,'periodo':np.ones(len(u),bool),'fuori':u.stallo==0,'ordinari':u.ordinario==1,'sotto':u.sotto==1,'picchi':u.ordinario==0}
            for cat,mask in selection.items():
                if g!='FULL' and cat not in ['stallo','periodo','ordinari']:continue
                b=u[mask];n=len(b)
                for k,ref in (controls if s=='c1' and cat in ['stallo','periodo'] else controls[:1]):
                    r=b[k].to_numpy();z=b[ref].to_numpy()
                    delta=np.log1p(r/100)-np.log1p(z/100)
                    keep=np.argsort(delta)[:-3]
                    g1,g2=[compound(d) if n else np.nan for d in (r,z)]
                    rows.append(dict(area=m,gruppo=g,sc=s,periodo=period,fase=cat,metodo=k,rif=ref,n=n,nuovo=g1,base=g2,extra=g1-g2,rel=relative(r,z) if n else np.nan,
                       euro=100*(g1-g2),senza3=compound(r[keep])-compound(z[keep]) if n>3 else np.nan,positivi=(delta>1.e-10).sum(),peggiori=(delta< -1.e-10).sum()))
    result=pd.DataFrame(rows);cost=pd.DataFrame(cost)
    for df,key_ in [(result,'risultati'),(cost,'esecuzioni')]:
        df.to_parquet(D/(key_+'.parquet'),index=False)
        save3(df[df.gruppo=='FULL'],key_)
    common=['area','gruppo','sc','periodo']
    pair=tot[tot.metodo=='AK'].merge(tot[tot.metodo=='Z'],on=common,suffixes=('','_Z'),validate='one_to_one')
    pair['delta_saldo']=pair.nav1-pair.nav1_Z
    pair['delta_tot']=pair.tot-pair.tot_Z
    pair['delta_dd']=pair.dd-pair.dd_Z
    pair['delta_eta']=pair.eta_max-pair.eta_max_Z
    p=result.query('fase=="periodo" and metodo=="AK" and rif=="Z"').merge(pair,on=common,validate='one_to_one')
    np.testing.assert_allclose(p.extra,p.delta_tot,atol=1.e-8)
    save3(pair[pair.gruppo=='FULL'],'saldo')
    pair.to_parquet(D/'saldo.parquet',index=False)
    sub=result[result.gruppo!='FULL']
    agg=sub.groupby(['area','sc','periodo','fase','metodo','rif']).agg(panieri=('n','size'),con_date=('extra','count'),vantaggi=('extra',lambda z:(z>1.e-8).sum()),peggiori=('extra',lambda z:(z< -1.e-8).sum()),mediana=('extra','median'),minimo=('extra','min'),massimo=('extra','max'),senza3=('senza3',lambda z:(z>1.e-8).sum()),n_senza3=('senza3','count')).reset_index()
    save3(agg,'meta')
    detail=sub.query('sc=="c1" and metodo=="AK" and rif=="Z" and fase=="stallo"').merge(pair[common+['delta_tot','delta_dd','delta_eta','delta_saldo']],on=common)
    save3(detail,'panieri')
    print(result.query('fase=="stallo" and sc=="c1" and periodo=="2022-24" and gruppo=="FULL" and metodo=="AK" and rif=="Z"').round(3).to_string(index=False))
    print(pair.query('gruppo=="FULL" and sc=="c1" and periodo=="2022-24"')[['area','tot','tot_Z','delta_saldo','dd','dd_Z','eta_max','eta_max_Z']].round(2).to_string(index=False))
if __name__=='__main__':stats()
