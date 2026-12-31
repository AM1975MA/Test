from modello import *
import sys,time
assert __debug__
aree=['TR','EU','USA']
panel=Path('fonte/Perseo_F29/frozen/corrette')
sorgente=Path('fonte')
def market(m):
    with np.load(f'sim8/{m}_mercato.npz') as z:
        days=pd.DatetimeIndex(z['days']);mo=z['mo']
    with np.load(panel/f'{m}.npz') as ar:
        names=ar['names'];dd=pd.DatetimeIndex(ar['dates']);ix=dd.get_indexer(days)
        assert np.all(np.diff(ix)==1) and ix.min()>=0 and days.is_unique
        if m!='TR':
            o,h,l,c,v=[ar[k][ix].astype(float) for k in ['open','high','low','close','volume']]
            div=np.zeros_like(o)
        else:
            with np.load('fonte/conto_TR/assi.npz') as a:
                np.testing.assert_array_equal(a['names'],names);np.testing.assert_array_equal(days,a['dates'])
            with np.load('fonte/conto_TR/barre.npz') as a:
                o,l,h,c,v,div,sp,obs=np.moveaxis(a['raw'],2,0)
                assert np.all(~np.isfinite(sp)|(sp==1))
                div=np.nan_to_num(div).astype(float);o=o.astype(float);c=c.astype(float);v=v.astype(float)
                o=np.where(obs==1,o,np.nan);c=np.where(obs==1,c,np.nan)
    u=pd.read_csv('fonte/W17/privato/universo.csv')
    ul=u[u.market==m].set_index('ticker').loc[names]
    assert ul.ammesso.all() and ul.index.is_unique and ul.gruppo17.notna().all()
    assert days.is_monotonic_increasing and str(days[-1].date())=='2026-11-02'
    assert np.array_equal(mo,np.flatnonzero(~days.to_period('M').duplicated()))
    o=np.where(np.isfinite(o)&(o>0),o,np.nan);c=np.where(np.isfinite(c)&(c>0),c,np.nan)
    good=np.isfinite(o)&np.isfinite(c)&np.isfinite(v)&(v>0)&(h>=l)&(l>0)
    # Massimi/minimi rettificati e prezzi hanno precisioni diverse.
    bad=good&((o>h*1.00001)|(o<l*.99999)|(c>h*1.00001)|(c<l*.99999))
    good&=~bad
    v=np.where(good,v,0.)
    other=ul['isin'].notna()&ul['isin'].isin(u.loc[u.market=='EU','isin'].dropna()) if m=='TR' else np.zeros(len(ul),bool)
    return dict(m=m,names=names,days=days,mo=mo,o=o,c=c,div=div,v=v,ul=ul,bad=bad,other=np.asarray(other))
def bench(d,idx):
    m=d['m'];u=d['ul'];us=(m=='USA')
    basket=['SPY','XLK','XLF','XLE','XLV','XLI','XLY','XLP','XLU','IWM'] if us else ['EXSA.DE']+[f'EXV{i}.DE' for i in range(1,10)]
    js=u.symbol.tolist();pos=[js.index(i) for i in basket]
    co=ratio(d['c'][:,pos],d['o'][:,pos]);co[:,1:]-=co[:,0,None]
    return pd.DataFrame(co,index=d['days']).reindex(idx).to_numpy()
def flagship(adv,valid,gr):
    # Ordinamento stabile per ADV decrescente all’interno di ogni famiglia.
    i,j=np.where(valid)
    keys=i*(gr.max()+1)+gr[j]
    sort=np.lexsort((j,-adv[i,j],keys))
    keep=sort[np.r_[True,np.diff(keys[sort])!=0]]
    out=np.zeros_like(valid);out[i[keep],j[keep]]=True
    assert len(keep)==len(np.unique(keys))
    return out
def make(d,extern):
    o=d['o'];c=d['c'];v=d['v'];idx=d['days'];ul=d['ul']
    own='SPY' if d['m']=='USA' else 'EXSA.DE'
    j=ul.symbol.tolist().index(own)
    a=ratio(c[:,j],o[:,j])
    f,x,tg=build(o,c,d['div'],a,extern)
    adv=pd.DataFrame(np.where(v>0,v*c,0)).rolling(21).mean().to_numpy()
    after=pd.to_datetime(ul.listing,errors='coerce').to_numpy()
    listed=np.isnat(after)[None,:]|(idx.to_numpy()[:,None]>=after)
    valid=(adv>=1e6)&np.isfinite(f).all(axis=2)&listed
    groups=pd.factorize(ul.gruppo17)[0]
    eligible=flagship(adv,valid,groups)
    return f,x,tg,adv,eligible,valid
def run(m,refs):
    ts=time.time()
    d=market(m);dates=d['days'];mo=d['mo'];n,N=d['o'].shape
    foreign=refs['EU'] if m=='USA' else refs['USA']
    xx=foreign.reindex(dates).to_numpy()
    assert (foreign.index.is_unique and dates.is_unique)
    f,x,tg,adv,eligible,valid=make(d,xx)
    pr,rows=model(f,x,tg['gap'],mo,True)
    audit=[]
    for u in [36,60,72]:
        cut=mo[u]; sub={k:(v[:cut] if k in ['o','c','v','div','days'] else v) for k,v in d.items()}
        fs,xs,tsub,ads,eligible0,_=make(sub,xx[:cut])
        np.testing.assert_array_equal(eligible[:cut],eligible0)
        np.testing.assert_allclose(f[:cut],fs,equal_nan=True)
        # Ricalcolo della finestra finale del prefisso, senza barre successive.
        b=mo[u-1];pred,rr=model(fs,xs,tsub['gap'],[b],True)
        for k in pr:np.testing.assert_allclose(pr[k][b:cut],pred[k][b:],equal_nan=True,rtol=1.e-10,atol=1.e-12)
        audit.append((m,u,str(dates[cut-1].date()),int(np.isfinite(pred['F']).sum()),0))
        del fs,xs,tsub,ads,pred
    k,j=np.where(np.isfinite(pr['F']))
    fields={'t':k.astype('int16'),'j':j.astype('int16'),'data':dates[k],'adv21':adv[k,j],
            'valido':valid[k,j],'ammesso':eligible[k,j],'comune':d['other'][j]}
    fields.update({a:f[k,j,i] for i,a in enumerate(['intraday','gap_mattino','mom5','vol21','mercato'])})
    fields.update({a:b[k,j] for a,b in pr.items()})
    pd.DataFrame(fields).to_parquet(Q/f'{m}_stime.parquet',index=False,compression='zstd')
    pd.DataFrame({'t':k.astype('int16'),'j':j.astype('int16'),**{a:b[k,j] for a,b in tg.items()}}).to_parquet(Q/f'{m}_esiti.parquet',index=False,compression='zstd')
    pd.DataFrame(x,index=dates).rename(columns=str).to_parquet(Q/f'{m}_estero.parquet')
    np.savez_compressed(Q/f'{m}_previsioni.npz',days=dates.to_numpy(),**pr)
    h=pd.DataFrame(rows,columns='inizio termine da fino ultimo_esito n_stimati'.split())
    h['area']=m;h['separazione']=h.inizio-h.ultimo_esito
    assert h.separazione.min()>=21
    h.to_csv(P/f'finestre_{m}.csv',index=False)
    print(m,len(k),'stime',time.time()-ts,flush=True)
    mask=eligible&np.isfinite(pr['F'])
    rec=dict(area=m,strumenti=N,sedute=n,prime_stime=dates[k.min()].date(),date_stima=len(np.unique(k)),
        barre_incoerenti=int(d['bad'].sum()),ticker_in_comune=int(d['other'].sum()),date_estero_assente=int((~np.isfinite(xx).all(1)).sum()),
        stime=len(k),liquide=(valid&np.isfinite(pr['F'])).sum(),selezionate=mask.sum(),gap_assente=(mask&~np.isfinite(tg['gap'])).sum(),
        con_5=(mask&np.isfinite(tg['y5'])).sum(),con_21=(mask&np.isfinite(tg['y21'])).sum())
    return rec,audit
if __name__=='__main__':
    assert (P/'rumore.ok').exists()
    refs={}
    for m in ['EU','USA']:
        d=market(m)
        refs[m]=pd.DataFrame(bench(d,d['days']),index=d['days'])
    audit=[];ris=[]
    for m in aree:
        a,b=run(m,refs);ris.append(a);audit+=b
    pd.DataFrame(ris).to_csv(P/'copertura.csv',index=False)
    pd.DataFrame(audit,columns='area mese fino valori errori'.split()).to_csv(P/'prefissi.csv',index=False)
