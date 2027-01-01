from market import *
import multiprocessing as mp,os
methods=['Z','I150']+[a+b for a in 'MFTLOR' for b in ['','2']]
test=methods[2:10]
def one(job):
    sc,k,h=job
    a=z.copy()
    if k not in ('Z','I150'):
        for t in (range(36) if h==-1 else [h]):
            pair=pre[k[0]][t]
            if min(pair)<0:continue
            i,b=mo[t]-1,mo[t+1]-1
            g=slice(i,b)
            # Ordini al giorno i+lag. In c1 si entra alla prima apertura del mese.
            if k.endswith('2'):
                a[g,1]=np.where(w[g,1]>0,np.where(z[g,0]==pair[0],pair[1],pair[0]),z[g,1])
            else:a[g]=np.where(w[g]>0,pair,z[g])
    assert (a[:mo[0]-1]==z[:mo[0]-1]).all()
    y,o,logs,_=run(a,sc,'I150' if k=='I150' else 'Z',0,cap)
    if k in ('Z','I150'):
        np.testing.assert_array_equal(y,refs['2020_'+sc+'_'+k])
    err,mc,_=tc.audit(e,o,0,y,sc,cap)
    v=y/fx;v0=refs['2020_'+sc+'_Z']/fx
    if k!='I150':np.testing.assert_array_equal(v[:mo[max(h,0)]+1],v0[:mo[max(h,0)]+1])
    i,b=mo[0],mo[-1]
    sel=(o['day']>=i)&(o['day']<b);f=o[sel]
    base=dict(area=m,sc=sc,regola=k,h=h,id=code(v),ordini=len(f),stop=f['stop'].sum(),commissioni=(f['fee']/fx[f['day']]).sum(),errore=err,cassa_min=mc)
    if h==-1:
        np.savez_compressed(P/f'conto_{m}_{sc}_{k}.npz',v=v,o=o,ids=a)
    else:
        np.savez_compressed(P/'isolati'/f'{m}_{h}_{k}.npz',v=v[i:b+1],o=f)
    r=100*(v[mo[1:]]/v[mo[:-1]]-1)
    return base,r,[(v[mo[s]:mo[t]+1]) for s,t in [(0,12),(12,24),(24,36),(0,24),(0,36)]] if h==-1 else [v[i:b+1]]
def summary(r,zr,base,v):
    pk=zr>=10
    return dict(**base,tot=compound(r),ordinari=compound(r[~pk]),picchi=compound(r[pk]) if pk.any() else np.nan,
        peggiora_picchi=((r<zr-1.e-8)&pk).sum(),n_picchi=pk.sum(),dd=dd(v),mesi_batte=(r>zr+1.e-8).sum(),mesi_positivi=(r>0).sum())
if __name__=='__main__':
    (P/'isolati').mkdir(exist_ok=True)
    stats=[];rows=[];month=[];single=[];ci=[]
    for m in ['TR','USA','EU']:
        e,d,_,names,z,w,q,run=tc.markets(m)
        fx=tc.rates(m,d);mo,months=cal(d)
        cap=round(10000*fx[0],2)
        with np.load(f'p09/{m}_conti.npz') as rf:refs={k:rf[k] for k in rf if k.startswith('2020_') and k.endswith(('Z','I150'))}
        with np.load(P/f'scelte_{m}.npz') as u:pre=dict(u)
        jobs=[(sc,k,-1) for sc in tc.S for k in methods]+[('c1',k,h) for h in range(36) for k in test]
        res={}
        with mp.get_context('fork').Pool(int(os.getenv('OP1_CORES','4'))) as worker:
            for j,(base,r,vs) in enumerate(worker.imap(one,jobs,chunksize=4)):
                sc,k,h=base['sc'],base['regola'],base['h']
                stats.append(base)
                if h==-1:
                    res[sc,k]=r
                    if k=='Z' and sc=='c1':
                        v=vs[-1]
                        (P/f'check_{m}.json').write_text(json.dumps(dict(returns=(v[1:]/v[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)))
                    for t,u in enumerate(months):month.append(dict(area=m,sc=sc,regola=k,mese=u,r=r[t],Z=res[sc,'Z'][t],picco=res['c1','Z'][t]>=10))
                    for v,(a,b,tag) in zip(vs,[(0,12,'2022'),(12,24,'2023'),(24,36,'2024'),(0,24,'2022-23'),(0,36,'2022-24')]):
                        zr=res['c1','Z'][a:b];rr=r[a:b];zz=res[sc,'Z'][a:b]
                        record=summary(rr,zr,dict(area=m,sc=sc,regola=k,periodo=tag),v)
                        record['peggiora_picchi']=((rr<zz-1e-8)&(zr>=10)).sum(); record['mesi_batte']=(rr>zz+1.e-8).sum()
                        dr=np.log1p(rr/100)-np.log1p(zz/100)
                        record.update(scarto=compound(rr)-compound(zz),delta_ord=compound(rr[zr<10])-compound(zz[zr<10]),rel_senza3=100*np.expm1(np.sort(dr)[:-3].sum()),saldo_base10000=10000*v[-1]/v[0])
                        rows.append(record)
                else:
                    zr=res['c1','Z']
                    out=summary(r,zr,dict(area=m,regola=k,mese=months[h],picco=zr[h]>=10,fino23=h<24),vs[0])
                    out.update(nel_mese=r[h],Z_mese=zr[h],delta_mese=r[h]-zr[h],delta_tot=compound(r)-compound(zr),tot23=compound(r[:24]),ord23=compound(r[:24][zr[:24]<10]),picchi23=compound(r[:24][zr[:24]>=10]))
                    single.append(out)
                if (j+1)%100==0:print(m,j+1,flush=True)
        for block in (3,6):
            rng=np.random.default_rng(20270101+block)
            idx=((rng.integers(0,36,(4999,36//block,1))+np.arange(block))%36).reshape(4999,36)
            diff=np.stack([np.log1p(res['c1',k]/100)-np.log1p(res['c1','Z']/100) for k in test],axis=1)
            draws=diff[idx].sum(1)
            marg=np.quantile(np.abs(draws-diff.sum(0)).max(1),.95)
            for k,raw,vec in zip(test,diff.sum(0),draws.T):
                ci.append(dict(area=m,regola=k,blocco=block,relativo=100*np.expm1(raw),inf=100*np.expm1(raw-marg),sup=100*np.expm1(raw+marg)))
        print(m,'ok',flush=True)
    save(rows,'conti');save(month,'mensili_conti');save(ci,'intervalli');save(single,'isolati');save(stats,'audit',P)
    x=pd.DataFrame(stats);save(x.groupby('area').agg(simulazioni=('id','size'),distinte=('id','nunique'),errore=('errore','max'),cassa_min=('cassa_min','min')).reset_index(),'controlli')
