from base import *
import multiprocessing as mp,time,os
def run(g):
    tag=key(m,g)
    with np.load(f'data/sim13r/{m}_piani.npz') as z:ids,w,q=(z[g+'_Z_'+k] for k in ('ids','w','q'))
    with np.load(f'data/orig/run/{m}_piani.npz') as z:mode,br,cp,shock=(z[g+'_'+k] for k in ('mode','br','cap','shock'))
    with np.load(f'data/orig/work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    total=q.sum(1);ind=np.minimum(1.5*q[:,1],total)
    Q=np.column_stack([total-ind,ind])
    j=ids.copy();j2=ids.copy();dec=[]
    with np.load(P/'previsioni'/f'{tag}.npz') as ar:
        for i,b in zip(mo,mo[1:]):
            t=i-1;sel=slice(t,b-1)
            a=ar[f'{t}_R']
            assert len(set(a))==2 and max(a)<len(names)
            j[sel]=np.where(w[sel]>0,a,ids[sel])
            j2[sel,1]=np.where(w[sel,1]>0,np.where(ids[sel,0]==a[0],a[1],a[0]),ids[sel,1])
            dec.append(dict(area=m,gruppo=g,mese=d[i].strftime('%Y-%m'),prima=int(a[0]),seconda=int(a[1]),giorni_diversi=np.any((j2[sel]!=ids[sel])&(w[sel]>0),1).sum()))
    assert np.array_equal(j2[:,0],ids[:,0])
    records=[];monthly=[];metrics=[];ar={}
    with np.load(f'p09/{m}_conti.npz') as ref:
        for sc,(lag,volume,bp,slip) in tc.S.items():
            nav={};rets={}
            for k,chosen in [('Z',ids),('I150',ids),('R',j),('R2',j2)]:
                y,o,logs,a=sim(m,chosen,w,mode,dist,cp,0,len(d)-1,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=(Q if k=='I150' else q),bm=int(e['bm']),margine_asta=pad)
                if g=='FULL' and k in ('Z','I150'):np.testing.assert_array_equal(y,ref[f'2020_{sc}_{k}'])
                err,mc,_=tc.audit(e,o,0,y,sc,cap)
                v=y/fx;nav[k]=v
                if k in ('R','R2'):np.testing.assert_array_equal(v[:mo[0]+1],nav['Z'][:mo[0]+1])
                ar[sc+k]=v;ar[sc+k+'_o']=o
                r=100*(v[mo[1:]]/v[mo[:-1]]-1);rets[k]=r
                meta=dict(area=m,gruppo=g,sc=sc,metodo=k)
                records.append(dict(**meta,errore=err,cassa_min=mc,id=code(v),ordini=len(o),stop=o['stop'].sum()))
                for t,i in enumerate(mo[:-1]):monthly.append(dict(**meta,mese=d[i].strftime('%Y-%m'),r=r[t],z=rets['Z'][t]))
                for l,f,periodo in [(0,36,'2022-24'),(36,58,'2025-26'),(0,12,'2022'),(12,24,'2023'),(24,36,'2024')]:
                    x=v[mo[l]:mo[f]+1];z=nav['Z'][mo[l]:mo[f]+1]
                    tr=o[(o['day']>=mo[l])&(o['day']<mo[f])]
                    ret=100*(x[-1]/x[0]-1);zr=100*(z[-1]/z[0]-1)
                    assert abs(compound(r[l:f])-ret)<1.e-7
                    dif=np.log1p(r[l:f]/100)-np.log1p(rets['Z'][l:f]/100)
                    metrics.append(dict(**meta,periodo=periodo,tot=ret,dd=dd(x),Z=zr,delta=ret-zr,delta_dd=dd(x)-dd(z),n_pos=(dif>1.e-10).sum(),
                       rel_senza3=100*np.expm1(np.sort(dif)[:-3].sum()),costi=(tr['fee']/fx[tr['day']]).sum(),ordini=len(tr),stop=tr['stop'].sum()))
                if g=='FULL' and sc=='c1' and k in ('R2','R'):
                    x=v[mo[0]:mo[36]+1]
                    (P/f'check_{m}_{k}.json').write_text(json.dumps(dict(returns=(x[1:]/x[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
    np.savez_compressed(P/'conti'/f'{tag}.npz',**ar,ids=j,ids2=j2)
    return records,monthly,metrics,dec
if __name__=='__main__':
    (P/'conti').mkdir(exist_ok=True)
    records=[];monthly=[];metrics=[];dec=[];start=time.time()
    for m in AREAS:
        e,d,names,fx=loadmk(m);mo=e['mo'][24:];assert len(mo)==59 and d[mo[36]].strftime('%Y-%m')=='2025-01'
        cap=round(10000*fx[0],2);env={'capital':cap};source=Path('x3/motore.py').read_text();assert source.count('cash=10000.')==1
        exec(compile(source.replace('cash=10000.','cash=capital'),'x3/motore.py','exec'),env)
        sim=env['prepara'](e,tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,),e['vol'])
        pad=np.broadcast_to(0.,e['op'].shape)
        with mp.get_context('fork').Pool(int(os.getenv('OP2_WORKERS','5'))) as pool:
            for i,(r,b,a,c) in enumerate(pool.imap(run,G)):
                records+=r;monthly+=b;metrics+=a;dec+=c
                if i%10==0:print(m,i,round(time.time()-start),flush=True)
        del e,sim,env
    for name,obj in [('audit',records),('mensili_conti',monthly),('conti',metrics),('decisioni',dec)]:
        df=pd.DataFrame(obj);df.to_parquet(P/(name+'.parquet'),index=False)
        if name=='conti':save(df[df.gruppo=='FULL'],'conti')
        if name=='audit':save(df.groupby('area').agg(conti=('id','size'),distinti=('id','nunique'),errore=('errore','max'),cassa_min=('cassa_min','min')).reset_index(),'controlli')
    df=pd.DataFrame(metrics);df=df[(df.gruppo!='FULL')&df.periodo.isin(['2022-24','2025-26'])]
    save(df.groupby(['area','periodo','sc','metodo']).agg(n=('tot','size'),vantaggi=('delta',lambda a:(a>1.e-9).sum()),mediana=('delta','median'),minimo=('delta','min'),massimo=('delta','max'),meno_calo=('delta_dd',lambda a:(a>1.e-9).sum())).reset_index(),'meta_conti')
