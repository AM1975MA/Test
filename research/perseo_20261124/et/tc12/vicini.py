"""Sensitivity of the post hoc F8M rule. Rebuild F from raw closes and dividends."""
from rientri import *
def neighborhood(m):
    e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        t=pd.DatetimeIndex(raw['dates']).get_indexer(d);assert t.min()>=0 and np.all(np.diff(t)==1)
        close=raw['close'][t]
    ch=np.where((close[1:]>0)&(close[:-1]>0),(close[1:]+e['div'][1:])/close[:-1]-1,np.nan)
    f=np.zeros(len(d))
    for h in range(mo[9]-1,len(d)):
        for v,weight in zip(j[h],w[h]):
            if weight<=0:continue
            u=np.sign(ch[h-21:h,v]);f[h]+=weight*(np.nanmean(u) if np.isfinite(u).sum()>=16 else 0.)
    # Reuse the exact project convention for machine-level ties in F.
    freq=pd.read_parquet('p10/caratteristiche.parquet',columns=['area','rialzi']).query('area==@m').rialzi.to_numpy()
    np.testing.assert_allclose(f[mo[9]-1:],freq[mo[9]-1:],rtol=0,atol=1.e-12)
    f=freq;rows=[];details=[];mt=mo[9:]-ix
    act=months[9:];z={sc:base['2024_'+sc+'_Z']/fx for sc in S}
    def delta(v):return np.diff(np.log(v[mt]))
    mask=delta(z['c1'])>=np.log(1.1)
    method=focus[m];table=pd.read_parquet('p11/previsioni.parquet').query("area==@m and eta==0 and azione=='A'").set_index('mese')
    archive=np.load(P/'estensione'/(m+'_conti.npz'))
    for age in range(21):
        for n in [7,8,9]:
            ids=j.copy();dec=[]
            for month,u,b in zip(act,mo[9:-1],mo[10:]):
                h=u-1
                if method=='F_PC' and f[h]>0 or method=='SoloP_A' and table.loc[month,'vetoP']:continue
                a=plan(h,b,age,method.split('_')[-1])
                if a is None:continue
                stop=b-3
                for l in range(h+n,stop):
                    if f[l]>0:stop=l;break
                ids[h:stop]=a[:stop-h]
                dec.append((month,stop,stop-h))
            for sc in S:
                v,o=sim(ids,sc);v=v/fx;rz=delta(z[sc]);r=delta(v);p=r-rz
                if age==0 and n==8:
                    tag=sc+'_'+method+'_F8M'
                    np.testing.assert_array_equal(ids[ix:],archive[tag+'_piano'])
                    np.testing.assert_array_equal(o,archive[tag+'_ordini'])
                    np.testing.assert_array_equal(v,archive[tag])
                g=(p[~mask].sum()>1.e-10 and v[-1]>z[sc][-1]+1.e-7)
                rows.append(dict(area=m,ingresso=method,eta=age,scenario=sc,prima=n,saldo=v[-1],vsZ=v[-1]-z[sc][-1],cambi=len(dec),
                     ord_pct=compound(r[~mask]),forti_pct=compound(r[mask]),min_pp=100*min(np.exp(r[mask])-np.exp(rz[mask])) if mask.any() else np.nan,
                     saldo_ord=int(g),aggregato=int(g and p[mask].sum()>=-1.e-10) if mask.any() else np.nan,
                     pieno=int(g and p[mask].sum()>=-1.e-10 and (p[mask]>=-1.e-10).all()) if mask.any() else np.nan))
                if age==0:
                    for month,l,length in dec:
                        i=list(act).index(month)
                        details.append(dict(area=m,scenario=sc,prima=n,mese=month,durata=length,segnale=d[l].date(),apertura=d[l+S[sc][0]].date(),F=f[l],r_pct=100*np.expm1(r[i]),vsZ_pp=100*(np.exp(r[i])-np.exp(rz[i]))))
    return rows,details
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:out=list(pool.map(neighborhood,areas))
    for i,k in enumerate(['vicini','scadenze']):save([row for a in out for row in a[i]],k)
