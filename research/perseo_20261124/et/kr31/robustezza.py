"""Confronti abbinati. Ogni gruppo mantiene il proprio c1 di riferimento per fissare i mesi forti."""
from conto import *
RULE=['IF','I','F','Debole','IF5','Rientro','Prudente','Lieve','Comune']
def agg(extra=False):
    t=pd.read_csv(D/'conti.csv')
    if extra:t=pd.concat([t,pd.read_csv(D/'nuovi.csv')],ignore_index=True)
    z=t[t.regola=='Z'];ix=['area','gruppo','scenario']
    fields='stallo toll ordinari picchi triennio calo finale forti ord22 sopra5 top3 recente spese36 dd36 ordini'.split()
    q=t[t.regola!='Z'].copy().merge(z[ix+fields],on=ix,suffixes=('','_z'),validate='many_to_one')
    for k in fields:q['d_'+k]=q[k]-q[k+'_z']
    q['saldo_pct']=100*(q.finale/q.finale_z-1)
    q['stallo_ok']=q.d_stallo<0;q['saldo_ok']=q.saldo_pct>=-1e-8;q['ord_ok']=q.d_ordinari>1.e-8
    q['forti_ok']=(q.d_picchi>=-1e-8)&(q.n_picchi>0)
    q['ord_picchi']=q.ord_ok&q.forti_ok
    q['insieme']=q.ord_picchi&q.stallo_ok&q.saldo_ok
    q['severo']=q.insieme&(q.persi==0)
    q['g9']=(q.d_ord22>=10)&(q.d_forti>=-1e-8)&(q.senza3_22>0)&(q.d_stallo<=-40)&q.saldo_ok&(q.d_calo>=-2)
    q['semplice']=(q.d_ord22>1e-8)&(q.d_forti>=-1e-8)&(q.d_stallo<0)&(q.saldo_pct>1e-8)
    q['due']=q.groupby(['area','regola','gruppo']).insieme.transform(lambda x:x.sum())
    q['coppia']=q.gruppo.str[:2]
    save(q,'delta',True)
    f=q[(q.gruppo=='FULL')&(q.regola!='Comune')]
    cols=['area','scenario','regola','saldo_pct','d_triennio','d_ordinari','d_picchi','persi','d_top3','d_sopra5','d_ord22','d_forti','persi_H','d_stallo','d_toll','d_calo','d_spese36','senza3','senza3_22','insieme','severo','g9']
    save(f[cols],'scenari')
    a=f.groupby(['area','regola'],as_index=False)[['ord_ok','forti_ok','stallo_ok','saldo_ok','ord_picchi','insieme','severo','g9']].sum();save(a,'tenuta')
    rows=[]
    for (m,sc,k),u in q[q.gruppo!='FULL'].groupby(['area','scenario','regola']):
        assert len(u)==30
        pairs=u.groupby('coppia')
        rows.append(dict(area=m,scenario=sc,regola=k,con_picchi=(u.n_picchi>0).sum(),ord=u.ord_ok.sum(),saldo=(u.saldo_pct>1.e-8).sum(),stallo=u.stallo_ok.sum(),toll=(u.d_toll<0).sum(),
          picchi=u.forti_ok.sum(),singoli=((u.persi==0)&(u.n_picchi>0)).sum(),ord_picchi=u.ord_picchi.sum(),insieme=u.insieme.sum(),severo=u.severo.sum(),
          coppie=pairs.insieme.all().sum(),coppie_severe=pairs.severo.all().sum(),g9=u.g9.sum(),semplice=u.semplice.sum(),
          ord_med=u.d_ordinari.median(),forti_med=u.d_picchi.median(),saldo_med=u.saldo_pct.median(),stallo_med=u.d_stallo.median(),
          ord22_med=u.d_ord22.median(),picchi13_med=u.d_forti.median(),migliora_top3=(u.d_top3>=-1e-8).sum(),salva5=(u.d_sopra5>=-1e-8).sum()))
    a=save(rows,'panieri');save(a[a.scenario=='c1'],'panieri_c1')
    s=q[q.scenario.isin(['c1','c2'])].groupby(['area','gruppo','regola'])[['insieme','severo','ord_picchi','g9','semplice']].all().reset_index()
    save(s[s.gruppo!='FULL'].groupby(['area','regola'],as_index=False)[['insieme','severo','ord_picchi','g9','semplice']].sum(),'ritardo')
    print(a.query("scenario=='c1' and regola in ['IF','Rientro','Prudente','Debole']").round(2).to_string(index=False))
    print('c1 e c2',s[(s.gruppo=='FULL')&s.insieme].to_string(index=False))
def resample(extra=False):
    keys=[];M=[];det=[];months=[]
    sig=pd.read_csv(D/'azioni.csv').query("gruppo=='FULL'")
    for m in AREAS:
        nav=read(D/f'{m}_FULL_nav.npz');mo=read(D/f'{m}_date.npz')['mo']
        if extra:nav.update(read(D/f'{m}_FULL_aggiunta.npz'))
        sg=(pd.read_csv(D/f'{m}_extra.csv') if extra else sig[sig.area==m]).set_index('mese')
        origin=monthly(nav['c1_Z'],mo)
        for sc in S:
            z=monthly(nav[sc+'_Z'],mo)
            for k in RULE[:-1]:
                r=monthly(nav[sc+'_'+k],mo)
                keys.append(dict(area=m,scenario=sc,regola=k))
                M.append(1e4*(r-z))
                a=pd.DataFrame(dict(area=m,scenario=sc,regola=k,mese=ME,tri=tri,forte=(origin>=np.log1p(.1)),H=isH,ord22=ord22,base=100*np.expm1(z),variante=100*np.expm1(r),pp=100*(np.exp(r)-np.exp(z)),log_pb=1e4*(r-z)))
                months.append(a.join(sg[['stato',k]].rename(columns={k:'attivo'}),on='mese'))
                if sc=='c1':
                    for year in range(2022,2027):
                        b=ME.str.startswith(str(year))
                        det.append(dict(**keys[-1],anno=year,base=perf(z[b]),variante=perf(r[b]),delta_pp=perf(r[b])-perf(z[b]),senza_anno_pp=perf(r[~b])-perf(z[~b])))
    a=save(pd.concat(months,ignore_index=True),'mesi',True)
    save(a[(a.scenario=='c1')&a.tri&a.forte&(~a.regola.isin(['I','F']))][['area','regola','mese','base','variante','pp']],'picchi')
    save(det,'anni')
    rows=[]
    for tag,mask in [('2022-24',tri),('attivi',tri|recent),('intero',period>=0)]:
        x=np.stack(M,axis=1)[mask];n=len(x);mu=x.mean(0)
        for block in (3,6,12):
            rng=np.random.default_rng(20270131+block)
            idx=(rng.integers(0,n,(4999,(n+block-1)//block,1))+np.arange(block))%n
            bs=idx.reshape(len(idx),-1)[:,:n]
            counts=np.bincount((bs+np.arange(len(bs))[:,None]*n).ravel(),minlength=len(bs)*n).reshape(-1,n)
            boot=counts@x/n
            se=boot.std(0,ddof=1);ok=se>1.e-8
            mx=np.max(abs((boot[:,ok]-mu[ok])/se[ok]),axis=1)
            critical=np.quantile(mx,.95,method='higher')
            for j,k in enumerate(keys):
                rows.append(dict(**k,periodo=tag,blocco=block,n=n,media_pb=mu[j],low=mu[j]-critical*se[j] if ok[j] else np.nan,high=mu[j]+critical*se[j] if ok[j] else np.nan,p=(1+(mx>=abs(mu[j]/se[j])).sum())/5000 if ok[j] else np.nan))
    b=save(rows,'bande',True);save(b[b.blocco==6],'bande')
    save(b.assign(positive=b.low>0,negative=b.high<0).groupby(['periodo','blocco'],as_index=False).agg(positive=('positive','sum'),negative=('negative','sum'),valide=('low','count')),'famiglia')
    print(b.query("regola=='IF' and scenario=='c1' and periodo=='2022-24' and blocco==6").round(2).to_string(index=False))
if __name__=='__main__':agg();resample()
