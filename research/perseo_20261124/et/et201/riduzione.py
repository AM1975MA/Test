"""ET201. Eseguire da lab. La costruzione delle maschere precede la valutazione ex post."""
import os,sys
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
sys.path[:0]=['et182','et195']
from base195 import idx
from select182 import ranks

T=Path('tmp201')
O=Path('et201/out')
AREAS=['TR','EU','USA']
LABELS=['A','H','M']+[f'P{i:02}' for i in range(1,91)]
B=12000
SEED=20261227
def save(df,path):
    df.to_csv(path,index=False,float_format='%.12g')

def links(r):
    # Statistiche di ciascuna coppia sul sottoinsieme esatto delle sedute comuni.
    valid=np.isfinite(r)
    x=np.ascontiguousarray(np.where(valid,r,0.).T)
    ok=np.ascontiguousarray(valid.T,dtype=float)
    n=ok@ok.T
    s=x@ok.T
    square=(x*x)@ok.T
    cov=n*(x@x.T)-s*s.T
    var=np.maximum(n*square-s*s,0)
    den=np.sqrt(var*var.T)
    rho=np.divide(cov,den,out=np.zeros_like(cov),where=den>0)
    near=(n>=110)&(rho>=.95)
    assert np.array_equal(near.T,near)
    return near

def reduce_month(prefix,rank,base):
    # prefix contiene solo chiusure già note. Un rendimento richiede due osservazioni consecutive.
    assert len(prefix)>=127
    r=np.diff(np.log(prefix[-127:,rank]),axis=0)
    near=links(r)
    leader=np.full(base.shape[1],-1,dtype=np.int32)
    keep=np.stack([base,base.copy(),base.copy()])
    sizes=[]
    for i,code in enumerate(rank):
        if leader[code]>=0:continue
        pos=np.flatnonzero(near[i]&(leader[rank]<0))
        selected=rank[pos] if len(pos) else np.array([code])
        assert selected[0]==code
        leader[selected]=code
        sizes.append(len(selected))
        if len(selected)==1:continue
        have=base[:,selected]
        number=have.sum(1)
        seq=have.cumsum(1)
        for h,target in ((1,np.ones_like(number)),(2,(number+1)//2)):
            subset=have&(seq==target[:,None])
            assert np.array_equal(subset.sum(1),number>0)
            keep[h][:,selected]=subset
    assert np.all(leader[rank]>=0) and (leader>=0).sum()==len(rank)
    assert np.all(keep<=base[None]) and np.array_equal(keep[1].sum(1),keep[2].sum(1))
    assert (keep[:,:,leader<0]==base[None,:,leader<0]).all()
    assert keep[1,-1,rank].sum()==len(sizes)
    return leader,keep.reshape(-1,len(leader)),np.array(sizes)

def prefix_check(prefix,rank,base,leaders,keep):
    # Algoritmo indipendente, usa covarianze centrate su coppie comuni.
    r=np.diff(np.log(prefix),axis=0)[-126:,rank]
    left=np.ones(len(rank),bool)
    test=np.full_like(leaders,-1)
    for i,code in enumerate(rank):
        if not left[i]:continue
        test[code]=code
        left[i]=False
        f=np.isfinite(r[:,i])
        if f.sum()<110:continue
        rem=np.flatnonzero(left)
        if not len(rem):break
        x=r[f,i,None]
        y=r[f][:,rem]
        obs=np.isfinite(y)
        n=obs.sum(0)
        x0=np.where(obs,x,0.)
        y0=np.where(obs,y,0.)
        xc=np.where(obs,x0-x0.sum(0)/np.maximum(1,n),0.)
        yc=np.where(obs,y0-y0.sum(0)/np.maximum(1,n),0.)
        denom=np.sqrt((xc*xc).sum(0)*(yc*yc).sum(0))
        yes=(n>=110)&(denom>0)&((xc*yc).sum(0)>=.95*denom)
        hit=rem[yes]
        test[rank[hit]]=code
        left[hit]=False
    np.testing.assert_array_equal(test,leaders)
    for j in (0,30,60,90):
        groups={}
        for code in rank:
            if base[j,code]:groups.setdefault(test[code],[]).append(code)
        for h in (1,2):
            manual=base[j].copy()
            manual[rank]=False
            for names in groups.values():
                manual[names[0 if h==1 else (len(names)-1)//2]]=True
            np.testing.assert_array_equal(manual,keep[91*h+j])

def source(m):
    z=np.load(f'tmp/prices_{m}.npz')
    d=pd.DatetimeIndex(z['dates'])
    assert d.is_unique and d.is_monotonic_increasing
    names=pd.Index(z['tickers'][:-2])
    fam=pd.read_csv(f'tmp/families_{m}.csv')
    assert names.is_unique and np.array_equal(names,fam.ticker)
    orig=ranks(m,fam.family.to_numpy(),names)
    starts=np.flatnonzero(~d.to_period('M').duplicated()&(d>='2024-01-01')&(d<'2026-11-01'))
    assert len(starts)==34
    n=len(names)
    base=np.vstack((np.ones(n,bool),np.load(f'tmp/mask_{m}.npy')))[idx].astype(bool)
    assert base.shape==(91,n) and base[-1].all()
    c=z['close'][-len(d):]
    assert c.shape==(len(d),n)
    close=np.where(z['low_observed'][:,:n]&(c>0),c,np.nan)
    records=[];leaders=[];masks=[];rankings=np.full((34,n),-1,np.int32)
    for t,k in enumerate(starts):
        rank=orig[str(d[k])[:7]]
        assert (rank>=0).all() and len(np.unique(rank))==len(rank)
        rankings[t,rank]=np.arange(len(rank))
        lead,keep,size=reduce_month(close[:k],rank,base)
        check=t in (0,17,33)
        if check:prefix_check(close[:k].copy(),rank,base,lead,keep)
        leaders.append(lead)
        masks.append(keep)
        records.append(dict(area=m,data=d[k].date(),prima_chiusura=d[k-127].date(),ultima_chiusura=d[k-1].date(),
          catalogo=n,classificati=len(rank),fuori_graduatoria=n-len(rank),gruppi=len(size),multipli=(size>1).sum(),
          massimo=size.max(),rimossi=len(rank)-len(size),quota_rimossa=1-len(size)/len(rank),
          residui_catalogo=keep[181].sum(),prefisso_indipendente=int(check)))
    mask=np.stack(masks,axis=1)
    lead=np.stack(leaders)
    dates=d[starts].to_numpy(dtype='datetime64[ns]')
    assert mask.shape==(273,34,n)
    np.savez_compressed(T/f'riduzione_{m}.npz',mask=mask,leaders=lead,dates=dates,rankings=rankings)
    print(m,'maschere pronte',mask.shape,flush=True)
    return pd.DataFrame(records)

def signal(m,rng):
    z=np.load(f'tmp/prices_{m}.npz')
    d=pd.DatetimeIndex(z['dates'])
    op=z['O'][:,:-2];observed=z['observed'][:,:-2]
    q=np.load(T/f'riduzione_{m}.npz')
    lead=q['leaders'];dates=pd.DatetimeIndex(q['dates'])
    rankings=q['rankings'];masks=q['mask'][90::91]
    rows=[];prev={};previous_drop={};previous_classified=None
    for t,day in enumerate(dates):
        k=d.get_loc(day)
        a=np.flatnonzero(rankings[t]>=0)
        rank=a[np.argsort(rankings[t,a])]
        assert np.all(rankings[t,rank]==np.arange(len(rank)))
        kept=masks[:,t][:,rank];num=kept[1].sum()
        assert kept[0].all() and kept[2].sum()==num
        # Controlli di pari dimensione, nuova estrazione indipendente per area e mese.
        draws=np.argsort(rng.random((90,len(rank))),axis=1)<num
        assert np.all(draws.sum(1)==num)
        pick=np.vstack([kept,draws])
        obs=observed[k,rank]&observed[k+20,rank]
        assert (op[k,rank[obs]]>0).all() and (op[k+20,rank[obs]]>0).all()
        ret=np.full(len(rank),np.nan)
        ret[obs]=op[k+20,rank[obs]]/op[k,rank[obs]]-1
        assert np.isfinite(ret[obs]).all()
        med=np.median(ret[obs])
        winners=np.flatnonzero(obs)[np.argsort(-ret[obs],kind='stable')]
        winner=winners[0];topdec=winners[:int(np.ceil(len(winners)*.1))]
        for label,keep in zip(LABELS,pick):
            ids=np.flatnonzero(keep);j=ids[obs[ids]]
            top=ids[:10];observed_top=top[obs[top]]
            assert len(j)>10 and len(observed_top)>0 and len(top)==10
            ic=np.corrcoef(-np.arange(len(j)),rankdata(ret[j]))[0,1]
            now=set(rank[top]);gone=set(rank[~keep])
            count=len(now-prev[label]) if t else np.nan
            rientri=len(set(rank[ids])&previous_drop[label]) if t else np.nan
            usciti=len(gone&(previous_classified-previous_drop[label])) if t else np.nan
            prev[label]=now;previous_drop[label]=gone
            active_groups=lead[t,rank[top]]
            x=ret[observed_top].mean()
            rows.append(dict(area=m,data=day.date(),esito=d[k+20].date(),filtro=label,classificati=len(ids),
              valutabili=len(j),copertura=len(j)/len(ids),IC=ic,primi10_validi=len(observed_top),r10=x,
              mediana_A=med,extra10=x-med,turnover10=count/10,diversi_da_A=(~keep[:10]).sum(),
              gruppi_top10=len(np.unique(active_groups)),prima_persa=int(not keep[winner]),
              quota_persa=(~keep[topdec]).mean(),rientri=rientri,uscite=usciti))
        previous_classified=set(rank)
    return pd.DataFrame(rows)

def analysis(m,df,weights):
    g=df.groupby('filtro',sort=False)
    av=g.mean(numeric_only=True)
    assert list(av.index)==LABELS
    av['sd_IC']=g.IC.std()
    av['IR_IC']=av.IC/av.sd_IC
    av['mesi_pos_IC']=g.IC.apply(lambda z:(z>0).sum())
    av['mesi_prima_persa']=g.prima_persa.sum()
    av['mesi_primi10_diversi']=g.diversi_da_A.apply(lambda z:(z>0).sum())
    av['tot_rientri']=g.rientri.sum();av['tot_uscite']=g.uscite.sum()
    tab=pd.concat([av.iloc[:3],av.iloc[3:].quantile([.05,.5,.95]).set_axis(['P_p05','P_mediana','P_p95'])]).rename_axis('filtro')
    blocks=[]
    for year,h in df.groupby(pd.to_datetime(df.data).dt.year):
        z=h.groupby('filtro',sort=False)
        u=z[['IC','extra10','turnover10','prima_persa','quota_persa','gruppi_top10']].mean()
        u['IR_IC']=u.IC/z.IC.std();u['mesi']=z.size()
        u=pd.concat([u.iloc[:3],u.iloc[3:].median().to_frame('P_mediana').T]).rename_axis('filtro')
        blocks.append(u.assign(anno=year,area=m))
    out=[]
    for metric in ('IC','IR_IC','extra10','turnover10','prima_persa','quota_persa','gruppi_top10'):
        col='IC' if metric=='IR_IC' else metric
        v=df.pivot(index='data',columns='filtro',values=col).loc[:,LABELS].to_numpy()
        if metric=='turnover10':
            assert np.isnan(v[0]).all()
            v=v[1:];w=weights[:,1:]
        else:w=weights
        assert np.isfinite(v).all()
        denom=w.sum(1,keepdims=True)
        boot=w@v/denom
        if metric=='IR_IC':boot=boot/np.sqrt((w@(v*v)-denom*boot*boot)/(denom-1))
        assert np.isfinite(boot).all()
        random_center=np.median(boot[:,3:],axis=1)
        for h,label in [(1,'H'),(2,'M')]:
            for ctrl in ['A','P_mediana']:
                diff=av.loc[label,metric]-tab.loc[ctrl,metric]
                delta=boot[:,h]-(boot[:,0] if ctrl=='A' else random_center)
                lo,hi=np.quantile(delta,[.025,.975])
                out.append(dict(area=m,misura=metric,filtro=label,controllo=ctrl,delta=diff,p025=lo,p975=hi,
                    quota_delta_positiva=np.mean(delta>0),delta_positivo_su_90=(av.loc[label,metric]>av.iloc[3:][metric]).sum()))
    return av.assign(area=m).reset_index(),tab.assign(area=m).reset_index(),pd.DataFrame(out),pd.concat(blocks).reset_index()

def main():
    T.mkdir(exist_ok=True);O.mkdir(parents=True,exist_ok=True)
    if '--solo-segnale' not in sys.argv:
        save(pd.concat([source(m) for m in AREAS]),O/'riduzione.csv')
    if '--solo-maschere' in sys.argv:return
    rng=np.random.default_rng(SEED)
    brng=np.random.default_rng(SEED+6)
    cal=((brng.integers(34,size=(B,6,1))+np.arange(6))%34).reshape(B,-1)[:,:34]
    weights=np.array([np.bincount(j,minlength=34) for j in cal],float)
    allrows=[];results=[]
    for m in AREAS:
        df=signal(m,rng)
        allrows.append(df)
        result=analysis(m,df,weights)
        results.append(result)
        print(result[1][['area','filtro','classificati','IC','IR_IC','extra10','mesi_prima_persa']].to_string(index=False),flush=True)
    save(pd.concat(allrows),T/'rumore_mesi.csv')
    for frames,path in zip(zip(*results),[T/'rumore_repliche.csv',O/'rumore.csv',O/'rumore_blocchi.csv',O/'rumore_anni.csv']):
        save(pd.concat(frames),path)

if __name__=='__main__':main()
