from engine import *
from stats3 import group
def more(g):
    tag=key(m,g)
    with np.load(f'data/orig/run/{m}_piani.npz') as z:mode,br,cp,shock=(z[g+'_'+k] for k in ('mode','br','cap','shock'))
    with np.load(f'data/orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    ids,w,q=zplans(m,g)
    a=cal[cal.gruppo==g].sort_values('mese')
    flags=a.stallo.to_numpy().astype(bool)
    plans={k:[None]*len(d) for k in ['ZE','ZK']}
    count=[];ar={};test=[];rows=[]
    with np.load(D/'segnali'/f'{tag}.npz') as u:
        for i,(l,h) in enumerate(zip(mo,mo[1:])):
            if not flags[i]:count.append((0,0,np.nan,np.nan));continue
            n=int(u[f'{i}_A_K']);rank=u[f'{i}_A_ids'];target=[]
            for t in range(l-1,h-1):
                old={int(j):float(p) for j,p in zip(ids[t],w[t]) if p>0 and j<len(names)}
                if len(old)==0:target.append(0);continue
                plans['ZE'][t]=[(j,1/len(old)) for j in old]
                if len(old)==2 and n!=2:
                    first,second=old
                    if n==1:plans['ZK'][t]=[(first,1.)]
                    else:
                        rest=[second];picked={groups[first],groups[second]}
                        for j in rank:
                            if groups[j] in picked:continue
                            rest.append(int(j));picked.add(groups[j])
                            if len(rest)==n-1:break
                        size=sum(old.values())
                        plans['ZK'][t]=[(first,old[first]/size)]+[(r,old[second]/(size*len(rest))) for r in rest]
                target.append(len(plans['ZK'][t] or old))
            count.append((n,len(target),np.mean(target),sum(v==n for v in target)))
    with np.load(D/'attrib'/f'{tag}.npz') as ref,np.load(D/'conti'/f'{tag}.npz') as orig:
        for sc,(lag,volume,bp,slip) in tc.S.items():
            z=orig[sc+'Z']
            for k,pl in plans.items():
                y,o,*_=sim(m,ids,w,mode,dist,cp,0,len(d)-1,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=int(e['bm']),margine_asta=pad,scelte=pl)
                v=y/fx;err,mc,book=tc.audit(e,o,0,y,sc,cap)
                if sc=='c1':
                    np.testing.assert_array_equal(v,ref[k]);np.testing.assert_array_equal(o,ref[k+'_o'])
                else:ar[sc+k]=v;ar[sc+k+'_o']=o
                test.append(dict(area=m,gruppo=g,sc=sc,metodo=k,err=err,mc=mc))
                for i,(l,h) in enumerate(zip(mo,mo[1:])):
                    n,days,same,sufficient=count[i]
                    rows.append(dict(area=m,gruppo=g,sc=sc,metodo=k,mese=d[l].strftime('%Y-%m'),stallo=int(flags[i]),Z=100*(z[h]/z[l]-1),ret=100*(v[h]/v[l]-1),K=n,sedute=days,piano=same,corrispondenti=sufficient,effettivi=book[l+1:h+1,3].mean()))
                for per,l,h in [('2022-24',mo[0],mo[36]),('2025-26',mo[36],mo[58])]:
                    test[-1]['dd_'+per]=dd(v[l:h+1]);test[-1]['eta_'+per]=age(v[:h+1])[l:].max()
                    test[-1]['saldo_'+per]=v[h]-z[h];test[-1]['saldo_nuovo_'+per]=v[h]
    np.savez_compressed(D/'extra'/f'{tag}.npz',**ar)
    return rows,test
def report(rows,test):
    x=pd.DataFrame(rows);t=pd.DataFrame(test)
    x.to_parquet(D/'stress_mese.parquet',index=False)
    t.to_parquet(D/'stress_audit.parquet',index=False)
    save3(x.query('sc=="c1" and gruppo=="FULL" and metodo=="ZK"'),'ZK_mesi')
    save3(t.groupby('area').agg(n=('err','size'),errore=('err','max'),cassa=('mc','min')).reset_index(),'audit_stress')
    t=t.set_index(['area','gruppo','sc','metodo'])
    arr=[]
    for (m,g,s,k),u in x.groupby(['area','gruppo','sc','metodo']):
        stats=t.loc[(m,g,s,k)]
        for p in ['2022-24','2025-26']:
            v=group(u,p)
            for name,b in [('stallo',v[v.stallo==1]),('periodo',v)]:
                r=b.ret.to_numpy();z=b.Z.to_numpy()
                delta=np.log1p(r/100)-np.log1p(z/100);keep=np.argsort(delta)[:-3]
                row=dict(area=m,gruppo=g,sc=s,metodo=k,periodo=p,fase=name,n=len(b),ret=compound(r) if len(b) else np.nan,Z=compound(z) if len(b) else np.nan,
                   extra=compound(r)-compound(z) if len(b) else np.nan,senza3=compound(r[keep])-compound(z[keep]) if len(b)>3 else np.nan,sopra=(delta>1.e-10).sum(),
                   uguali=(abs(delta)<=1.e-10).sum(),dd_tot=stats['dd_'+p],eta_tot=stats['eta_'+p],delta_saldo_tot=stats['saldo_'+p],saldo_tot=stats['saldo_nuovo_'+p])
                arr.append(row)
    summary=pd.DataFrame(arr)
    summary.to_parquet(D/'stress.parquet',index=False)
    save3(summary[summary.gruppo=='FULL'],'stress')
    agg=summary[summary.gruppo!='FULL'].groupby(['area','sc','metodo','periodo','fase']).agg(n=('extra','count'),vantaggi=('extra',lambda a:(a>1.e-8).sum()),mediana=('extra','median'),senza3=('senza3',lambda a:(a>1.e-8).sum()),n_senza3=('senza3','count')).reset_index()
    save3(agg,'meta_stress')
    ci=[]
    for k in ['ZK','ZE']:
        b=x.query("metodo==@k and gruppo=='FULL' and sc=='c1' and mese<'2025'")
        def mat(key):return b.pivot(index='mese',columns='area',values=key)[AREAS].to_numpy()
        mask=mat('stallo')
        for h in [3,6]:
            ix=((np.random.default_rng(20270101+h).integers(36,size=(4999,36//h,1))+np.arange(h))%36).reshape(4999,36)
            def ret(key):
                a=np.log1p(mat(key)/100)*mask
                return 100*np.expm1(a.sum(0)),100*np.expm1(a[ix].sum(1))
            p,a=ret('ret');q,c=ret('Z');obs=p-q;draw=a-c
            se=draw.std(0,ddof=1);z=np.quantile((abs(draw-obs)/np.maximum(se,1e-10)).max(1),.95)
            for i,m in enumerate(AREAS):
                ci.append(dict(area=m,metodo=k,blocco=h,extra=obs[i],inf=obs[i]-z*se[i],sup=obs[i]+z*se[i]))
    save3(ci,'intervalli_extra')
    print(summary.query('periodo=="2022-24" and fase=="stallo" and gruppo=="FULL" and metodo=="ZK"')[['area','sc','extra','senza3','sopra','dd_tot','eta_tot','delta_saldo_tot']].round(3).to_string(index=False))
    print(pd.DataFrame(ci).query('blocco==6').round(3).to_string(index=False))
if __name__=='__main__':
    (D/'extra').mkdir(exist_ok=True)
    full=pd.read_parquet(D/'date.parquet')
    rows=[];test=[]
    for m in AREAS:
        e,d,names,fx=loadmk(m);mo=e['mo'][24:];cal=full[full.area==m]
        uni=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market==@m").set_index('ticker').loc[names]
        groups=uni.gruppo17.to_numpy()
        cap=round(10000*fx[0],2);pad=np.broadcast_to(0.,e['op'].shape)
        sim=compile_engine(e,m,cap)
        for b,c in poolrun(more,G,6):rows+=b;test+=c
        del sim,e
    report(rows,test)
