from panel import *
import json
ST=['partecipazione','volatilita','persistenza']
PAIR=['BA','CB','CA','BD']
def band(area,ds,labels,hdr):
    # Serie allineate sul calendario locale. Per ciascun contrasto due medie,
    # includendo una serie nulla per gli incrementi appaiati.
    x=np.stack(ds,axis=1)
    good=np.isfinite(x)
    mask=good.any(1);lo,hi=np.flatnonzero(mask)[[0,-1]]
    x=x[lo:hi+1];n=len(x);k=x.shape[1];r=4999
    mu=np.nanmean(x,axis=0).reshape(-1,2)@np.array([1.,-1.])
    raw=np.column_stack([np.nan_to_num(x),np.isfinite(x).astype(float)])
    for size in (42,126):
        rng=np.random.default_rng(20270107+size)
        sums=np.vstack((np.zeros((1,2*k)),np.concatenate([raw,raw[:size]],axis=0).cumsum(axis=0)))
        nb,tail=divmod(n,size)
        buf=[]
        for start in range(0,r,128):
            idx=rng.integers(n,size=(min(128,r-start),nb+1))
            ix=idx[:,:nb];q=idx[:,-1]
            b=(sums[ix+size]-sums[ix]).sum(1)+sums[q+tail]-sums[q]
            val=div(b[:,:k],b[:,k:])
            buf.append(val[:,::2]-val[:,1::2])
        vals=np.concatenate(buf)
        # I replicati senza un dato stato non identificano il suo contrasto.
        se=np.nanstd(vals,axis=0,ddof=1);ok=np.isfinite(vals).all(1)
        assert np.all(se>0) and ok.sum()>r*.9
        crit=np.quantile(np.max(abs((vals[ok]-mu)/se),axis=1),.95)
        for tag,u,s in zip(labels,mu,se):
            hdr.append(dict(area=area,**tag,blocco=size,n_rep=int(ok.sum()),n_contrasti=len(labels),
                            media=u,se=s,crit=crit,inf=u-crit*s,sup=u+crit*s))
def split(year):
    return {'totale':year>0,'2022-24':(year>=2022)&(year<=2024),'2025':year==2025,'2026':year==2026}
def mix_analysis(area,h,state,z,yrs,mix,counts):
    L=pd.DataFrame({'anno':yrs,'stato':state,'IC':z}).dropna()
    for year in (2025,2026):
        for k,r in L[L.anno==year].groupby('stato'):
            counts.append(dict(area=area,H=h,anno=year,stato=int(k),date=len(r),ic=r.IC.mean()))
    l,r=[L[L.anno==i].groupby('stato').IC.agg(['mean','size']) for i in [2025,2026]]
    both=l.index.intersection(r.index)
    if not len(both):return
    l=l.loc[both];r=r.loc[both]
    w=l['size']/l['size'].sum();v=r['size']/r['size'].sum()
    a=w@l['mean'];b=v@r['mean'];comp=(v-w)@l['mean'];within=v@(r['mean']-l['mean'])
    assert abs(b-a-comp-within)<1e-10
    mix.append(dict(area=area,H=h,stati=len(both),n25=l['size'].sum(),n26=r['size'].sum(),
                    ic25=a,ic26=b,delta=b-a,composizione=comp,interno=within))
def leave(p):
    rows=[];ids=p['ids'];yr=p['dates'].year.to_numpy();ic=p['ic']
    ix=(yr>=2025)&np.isfinite(ic)
    for j in np.unique(ids[ix][np.isfinite(ids[ix])]):
        w=p['w'][ix]&(ids[ix]!=j)
        x=np.stack([stdrank(i[ix],w) for i in p['raw']],axis=2)
        new=partial(x,stdrank(p['y'][ix],w),w)
        new[~np.isfinite(stdrank(p['a'].set_index(['data','j']).anno.reindex(
          pd.MultiIndex.from_arrays([np.repeat(p['dates'][ix].to_numpy(),w.shape[1]),ids[ix].ravel()])).to_numpy().reshape(w.shape),w)).all(1)]=np.nan
        for year in (2025,2026):
            ok=(yr[ix]==year)&np.isfinite(new)
            if ok.sum():
                rows.append(dict(j=int(j),anno=year,date=ok.sum(),presente=((ids[ix][ok]==j).any(1)).sum(),
                   prima=ic[ix][ok].mean(),dopo=new[ok].mean(),delta=(new[ok]-ic[ix][ok]).mean()))
    q=pd.DataFrame(rows)
    q.to_csv(PR/'esclusioni.csv',index=False)
    s=q[q.presente>0].groupby('anno')
    return [dict(anno=year,esclusioni=len(b),n_min=b.date.min(),n_max=b.date.max(),
             min_ic=b.dopo.min(),max_ic=b.dopo.max(),min_delta=b.delta.min(),max_delta=b.delta.max(),
             cambi_segno=(b.prima*b.dopo<0).sum()) for year,b in s]
def run():
    verify()
    coverage=pd.read_csv(OUT/'copertura.csv')
    assert len(coverage)==6
    effects=[];models=[];bands=[];counts=[];mix=[];yearly=[];phases=[];checks=[]
    for m in ['USA','TR','EU']:
        ds=[];labs=[]
        for h in [5,21]:
            p=load(m,h)
            w,ok,y,x,dt,st=[p[k] for k in ('w','ok','y','x','dates','states')]
            year=dt.year.to_numpy();d=len(dt)
            r,pred,logs=evaluate(x,w,ok,y,h)
            r.index=dt
            r['partial']=p['ic'];r['direct']=p['direct']
            r['stato']=st@np.array([4.,2.,1.])
            for i,k in enumerate(ST):r[k]=st[:,i]
            r['previsto']=np.isfinite(pred[:,0,0]);r['fase']=np.arange(d)%h
            good=r[PAIR].notna().all(axis=1).to_numpy()
            assert np.array_equal(good,r['BA'].notna()) and np.array_equal(good,r['CB'].notna())
            for frac in (.55,.78,.95):
                end=int(d*frac)
                # Troncare anche la costruzione degli stati e la matrice dei titoli.
                past=features(p['a'].loc[p['a'].data<=dt[end-1]].drop(columns='y'),dt[:end])
                k=past['w'].shape[1]
                np.testing.assert_array_equal(past['ok'],ok[:end])
                np.testing.assert_allclose(past['x'],x[:end,:k],equal_nan=True,atol=1e-11)
                cnt=prefix(past['x'],past['w'],past['ok'],y[:end,:k],h,pred[:end,:k],end)
                checks.append(dict(area=m,H=h,taglio=dt[end-1].date(),date_previste=cnt))
            for t,stop,ct,mat in logs:assert stop+1+h<=t-21 and ct>=126
            z=pd.DataFrame([{'t':dt[t],'ultima_data_ammessa':dt[stop],'n':ct,
              **{name+str(i):mat[i,j] for j,name in enumerate(MODELS) for i in range(8)}} for t,stop,ct,mat in logs])
            z.to_parquet(PR/f'fit_{m}_{h}.parquet',index=False)
            a,b=np.where(w&r['previsto'].to_numpy()[:,None])
            pd.DataFrame(dict(data=dt[a],j=p['ids'][a,b].astype(int),**{name:pred[a,b,i] for i,name in enumerate(MODELS)})).to_parquet(PR/f'pred_{m}_{h}.parquet',index=False)
            r.to_parquet(PR/f'date_{m}_{h}.parquet')
            mix_analysis(m,h,r.stato.to_numpy(),p['ic'],year,mix,counts)
            if m=='USA' and h==5:
                save(leave(p),'esclusioni')
                l=r[good&(r.fase==0)]
                (PR/'richiesta.json').write_text(json.dumps({'event_returns':l.topB.tolist(),'placebo_returns':l.topA.tolist(),'seed':7017,'n_permutations':10000}))
            def add(name,a,b):
                n1,n0=np.isfinite(a).sum(),np.isfinite(b).sum()
                if min(n1,n0)>=126:
                    labs.append(dict(H=h,misura=name,n1=n1,n0=n0));ds.extend([a,b])
            for col in ('partial','direct'):
                for s in ST:
                    v=r[col].to_numpy()
                    a=np.where(r[s]==1,v,np.nan);b=np.where(r[s]==0,v,np.nan)
                    add(col+'_'+s,a,b)
                    for per,ix in split(year).items():
                        for level,u in enumerate([b,a]):
                            zz=u[np.isfinite(u)&ix]
                            effects.append(dict(area=m,H=h,misura=col,stato=s,livello=level,periodo=per,n=len(zz),media=zz.mean() if len(zz) else np.nan))
            for k in PAIR:
                v=r[k].to_numpy()
                add(k,v,np.where(np.isfinite(v),0.,np.nan))
            for per,ix in {**split(year),**{'a'+str(yy):year==yy for yy in np.unique(year)}}.items():
                f=r[ix];g=r[ix&good]
                yearly.append(dict(area=m,H=h,periodo=per,n_parziale=f.partial.count(),ic_parziale=f.partial.mean(),
                                   n_diretto=f.direct.count(),delta_diretto=f.direct.mean(),n_previsioni=len(g),**g[list('ABCD')+PAIR].mean().to_dict()))
                if per.startswith('a') or len(g)==0:continue
                for aa,bb in PAIR:
                    diff=g[aa+bb]
                    models.append(dict(area=m,H=h,periodo=per,confronto=aa+bb,n=len(g),prima=g.index[0].date(),ultima=g.index[-1].date(),
                                     ic1=g[aa].mean(),ic0=g[bb].mean(),delta=diff.mean(),vittorie=(diff>1.e-12).mean(),
                                     pari=(abs(diff)<=1.e-12).mean(),top_pb=(g['top'+aa]-g['top'+bb]).mean()*1e4))
            for phase,b in r[good].groupby('fase'):
                phases.append(dict(area=m,H=h,fase=phase,n=len(b),**b[PAIR].mean().to_dict()))
        band(m,ds,labs,bands)
    for data,name in [(effects,'condizioni'),(yearly,'periodi'),(counts,'stati'),(mix,'scomposizione'),(models,'modelli'),(phases,'fasi'),(checks,'prefissi'),(bands,'bande')]:
        save(data,name)
    print('run ok')
if __name__=='__main__':run()
