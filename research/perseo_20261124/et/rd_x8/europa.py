from core import *
def eu_aux(dt,names):
    """X8EU, controllo ausiliario sull'universo a un anno. Nessun input da X5."""
    with np.load('data/fonte/Perseo_F29/frozen/corrette/EU.npz') as b:
        np.testing.assert_array_equal(b['names'],names)
        k=pd.DatetimeIndex(b['dates']).get_indexer(dt)
        assert np.all(np.diff(k)==1) and k.min()>0
        o,l,hi,c,v=[b[key][k].astype(float) for key in ('open','low','high','close','volume')]
        obs=np.isfinite(o);div=np.zeros_like(c)
    valid=(obs==1)&(o>0)&(c>0)&(hi>=l)&(l>0)&(v>0)&(o<=hi*1.00001)&(o>=l*.99999)&(c<=hi*1.00001)&(c>=l*.99999)
    c=np.where(valid,c,np.nan);div=np.nan_to_num(div)
    ar=pd.DataFrame(np.where(valid,v*c,0)).rolling(21).mean().to_numpy()
    r=(c+div)/np.roll(c,1,axis=0)-1;r[0]=np.nan
    cash=div.cumsum(0)
    u=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market=='EU'").set_index('ticker').loc[names]
    assert u.ammesso.all() and u.gruppo17.notna().all()
    after=pd.to_datetime(u.listing,errors='coerce').to_numpy()
    gr=pd.factorize(u.gruppo17)[0]
    z=pd.DataFrame(index=dt,columns=['n','ampia','attivo','modelli']+[s+str(i) for s in 'FMUR' for i in [0,1]])
    z['attivo']=False;z['modelli']=False
    count=pd.DataFrame(np.isfinite(r)).rolling(252).sum().to_numpy()
    for t in range(252,len(dt)):
        sel=np.flatnonzero((ar[t]>=1e6)&(count[t]==252)&(np.isnat(after)|(dt[t].to_datetime64()>=after)))
        if len(sel)<10:continue
        def lead(ids,g):
            i=np.lexsort((ids,-ar[t,ids],g));return ids[i[np.r_[True,np.diff(g[i])!=0]]]
        j=lead(sel,gr[sel]);block=r[t-62:t+1,j]
        ok=np.ptp(block,0)>0;j=j[ok];block=block[:,ok]
        if len(j)<10:continue
        x=block-block.mean(0);x/=np.linalg.norm(x,axis=0)
        lab=connected_components(x.T@x>.98,directed=False)[1]
        j=lead(j,lab);z.loc[dt[t],'n']=len(j)
        if len(j)<10:continue
        def ret(a,b):return (c[b,j]+cash[b,j]-cash[a,j])/c[a,j]-1
        mom=ret(t-252,t-21);freq=np.sign(r[t-251:t-20,j]).mean(0)
        wide=(np.expm1(np.log1p(r[t-20:t+1,j]).sum(0))>0).mean()>.5
        if np.ptp(mom)==0 or np.ptp(freq)==0:continue
        std=lambda a:(rankdata(a)-rankdata(a).mean())/rankdata(a).std()
        z.loc[dt[t],['attivo','ampia']]=[True,int(wide)]
        for tag,sc in dict(F=freq,M=mom,U=std(freq)+std(mom),R=freq if wide else mom).items():
            z.loc[dt[t],[tag+'0',tag+'1']]=j[np.lexsort((j,-sc))[:2]]
    for col in z:
        if col not in ['attivo','modelli']:z[col]=pd.to_numeric(z[col])
    return z

if __name__=='__main__':
    with np.load('p09/EU_piani.npz') as a:
        d=pd.DatetimeIndex(a['date'])
        z=eu_aux(d,a['nomi'])
    b=z.groupby(z.index.year).agg(date=('attivo','size'),segnali=('attivo','sum'),mediana=('n','median')).reset_index()
    print(b)
    save(b,'copertura_eu')
    z.to_parquet(P/'seg_TE.parquet')
