from engine import *
from stats3 import group
def attribution(g):
    tag=key(m,g)
    with np.load(f'data/orig/run/{m}_piani.npz') as z:mode,br,cp,shock=(z[g+'_'+k] for k in ('mode','br','cap','shock'))
    with np.load(f'data/orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    ids,w,q=zplans(m,g)
    b=cal[cal.gruppo==g].sort_values('mese').copy()
    flags=b.stallo.to_numpy().astype(bool)
    plans={k:[None]*len(d) for k in ['ZE','ZF','ZK','Z2']}
    def act(t):
        actives={}
        for j,wt in zip(ids[t],w[t]):
            if j<len(names) and wt>0:actives[int(j)]=actives.get(int(j),0.)+wt
        return actives
    def equal(j):return [(s,1/len(j)) for s in j] if j else None
    with np.load(D/'segnali'/f'{tag}.npz') as ar:
        for i,(l,h,flag) in enumerate(zip(mo,mo[1:],flags)):
            if not flag:continue
            fav=act(l-1);n=int(ar[f'{i}_A_K']);rank=ar[f'{i}_A_ids']
            for t in range(l-1,h-1):
                old=act(t);li=list(old)
                plans['ZE'][t]=equal(li);plans['ZF'][t]=equal(fav or li)
                if len(li)<2:continue
                one,two=li
                mass=old[one]+old[two]
                plans['Z2'][t]=[(one,old[one]/mass),(two,old[two]/mass)]
                if n==1:plans['ZK'][t]=[(one,1.)]
                elif n>2:
                    extra=[two];used={groups[j] for j in li}
                    for j in rank:
                        if groups[j] not in used:
                            extra.append(int(j));used.add(groups[j])
                        if len(extra)==n-1:break
                    plans['ZK'][t]=[(one,old[one]/mass)]+[(s,old[two]/(mass*len(extra))) for s in extra]
    lag,volume,bp,slip=tc.S['c1'];ar={};audit=[]
    for k,target in plans.items():
        y,o,*_=sim(m,ids,w,mode,dist,cp,0,len(d)-1,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=int(e['bm']),margine_asta=pad,scelte=target)
        err,mc,_=tc.audit(e,o,0,y,'c1',cap)
        v=y/fx
        if k=='Z2':
            with np.load(D/'conti'/f'{tag}.npz') as orig:
                np.testing.assert_array_equal(v,orig['c1Z'])
                np.testing.assert_array_equal(o,orig['c1Z_o'])
        ar[k]=v;ar[k+'_o']=o
        b[k]=100*(v[mo[1:]]/v[mo[:-1]]-1)
        audit.append(dict(area=m,gruppo=g,metodo=k,err=err,cassa=mc))
    np.savez_compressed(D/'attrib'/f'{tag}.npz',**ar)
    return b[['area','gruppo','mese','stallo','Z','ZE','ZF','A2','AK','ZK']],audit
def summarize(allv,checks):
    df=pd.concat(allv,ignore_index=True);df.to_parquet(D/'passaggi.parquet',index=False)
    save3(df[df.gruppo=='FULL'],'passaggi_mese')
    check=pd.DataFrame(checks)
    save3(check.groupby('area').agg(n=('err','size'),err=('err','max'),cassa=('cassa','min')).reset_index(),'audit_extra')
    rows=[]
    for (m,g),a in df.groupby(['area','gruppo']):
        for per in ['2022-24','2025-26','2022-23']:
            u=group(a,per)
            for phase,t in [('stallo',u[u.stallo==1]),('periodo',u),('ordinari',u[u.Z<10])]:
                result={k:compound(t[k]) if len(t) else np.nan for k in ['Z','ZE','ZF','A2','AK','ZK']}
                z,ze,zf,a2,ak,zk=result.values()
                diff=dict(pesi=ze-z,blocco=zf-ze,lista=a2-zf,numero=ak-a2,totale=ak-z,solo_ZK=zk-z)
                if len(t):assert abs(sum(list(diff.values())[:4])-diff['totale'])<1.e-9
                rows.append(dict(area=m,gruppo=g,periodo=per,fase=phase,n=len(t),**result,**diff))
    out=pd.DataFrame(rows)
    out.to_parquet(D/'attribuzione.parquet',index=False)
    save3(out[out.gruppo=='FULL'],'attribuzione')
    sub=out[out.gruppo!='FULL']
    stat=sub.groupby(['area','periodo','fase']).agg(n=('solo_ZK','count'),vantaggi=('solo_ZK',lambda s:(s>1.e-8).sum()),mediana=('solo_ZK','median'),minimo=('solo_ZK','min'),massimo=('solo_ZK','max')).reset_index()
    save3(stat,'meta_ZK')
    print(out.query('gruppo=="FULL" and periodo=="2022-24"').round(3).to_string(index=False))
    print(stat.query('periodo=="2022-24" and fase=="stallo"').round(3).to_string(index=False))
if __name__=='__main__':
    (D/'attrib').mkdir(exist_ok=True)
    full=pd.read_parquet(D/'confronti_mese.parquet').query("sc=='c1'")
    allv=[];checks=[]
    for m in AREAS:
        e,d,names,fx=loadmk(m);mo=e['mo'][24:];cal=full[full.area==m]
        uni=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market==@m").set_index('ticker').loc[names]
        groups=uni.gruppo17.to_numpy()
        cap=round(10000*fx[0],2);pad=np.broadcast_to(0.,e['op'].shape)
        sim=compile_engine(e,m,cap)
        for b,c in poolrun(attribution,G,6):allv.append(b);checks+=c
        del sim,e
    summarize(allv,checks)
