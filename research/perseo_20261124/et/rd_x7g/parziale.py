from rumore_p import alert
from prova import *
from study import band
assert (Q/'okp').read_text()=='128'
a=[];b=[];c=[];e=[]
for m in ('USA','TR','EU'):
    labs=[];arr=[]
    for h in (5,21):
        z=pd.read_parquet(Q/f'{m}_{h}.parquet')
        p=z.parziale;f=alert(p,h)
        # IC parziale disponibile solo quando era possibile stimarlo sulla data di origine.
        dt=z.index
        for t in (len(z)//2,len(z)*3//4,len(z)-1):
            chunk=p.to_numpy().copy()
            chunk[t-21-h:]=-111
            np.testing.assert_allclose(alert(chunk[:t+1],h),f[:t+1],atol=1.e-10,equal_nan=True)
        x=z[['parziale','L','D','N','sceltaL','esito_disponibile']].copy()
        x['storico_parziale']=f
        x['segnale_applicabile']=(x.N>=8)&x.L.notna()&np.isfinite(f)
        x.to_parquet(Q/f'allarme_{m}_{h}.parquet')
        common=x.segnale_applicabile&p.notna()
        for k,r in [('P',pd.Series(f,index=dt)),('L',z.L)]:
            for tag,cal in [('tutte',dt.year>0),('2025',dt.year==2025),('2026',dt.year==2026)]:
                w=common&cal;pos=w&(r>0);neg=w&(r<=0)
                bad=w&(p<=0);up=w&(p>0);q=r[w];s=p[w]
                hit=(r[bad]<=0).mean();spec=(r[up]>0).mean()
                flag=cal&x.segnale_applicabile&(r<=0)
                a.append(dict(area=m,H=h,regola=k,periodo=tag,n=w.sum(),n_allarmi=neg.sum(),negativi=bad.sum(),
                    veri_allarmi=(neg&bad).sum(),sensibilita=hit,specificita=spec,
                    bilanciata=(hit+spec)/2,accuratezza=((q>0)==(s>0)).mean(),sempre_positivo=(s>0).mean(),
                    ic_positivo=p[pos].mean(),ic_debole=p[neg].mean(),contrasto=p[pos].mean()-p[neg].mean(),
                    delta_mse=(s**2-(s-q)**2).mean() if k=='P' else np.nan,
                    primo_avviso=dt[flag][0].date() if flag.any() else None,
                    primo_valutato=dt[neg][0].date() if neg.any() else None))
                if tag=='tutte' and w.sum()>=252:
                    if min(pos.sum(),neg.sum())>=63:
                        labs.append(dict(H=h,regola=k,misura='separazione',n1=pos.sum(),n2=neg.sum()))
                        arr.extend([p.where(pos),p.where(neg)])
                    if k=='P':
                        gain=(p**2-(p-r)**2).where(w)
                        labs.append(dict(H=h,regola=k,misura='delta_mse',n1=w.sum(),n2=w.sum()))
                        arr.extend([gain,pd.Series(0.,index=dt).where(w)])
        if m=='USA' and h==5:
            u=z.loc[(dt.year==2026)&z.icL.notna()].copy()
            v=z.loc[(dt.year==2026)&(z.L<=0)]
            gain=u.icL-u.F
            for month in sorted(u.index.month.unique()):
                omit=u.index.month==month
                c.append(dict(mese=month,n=omit.sum(),scarto_mese=gain[omit].mean(),quota=gain[omit].sum()/gain.sum(),
                              delta_senza=gain[~omit].mean(),top_pb_senza=1.e4*(u.topL-u.topF)[~omit].mean()))
            for k,raw,ok in [('L',v,v[v.icL.notna()]),('K',z.loc[(dt.year==2026)&(z.K<=0)],z.loc[(dt.year==2026)&(z.K<=0)&z.icK.notna()])]:
                e.append(dict(regola=k,primo=raw.index[0].date() if len(raw) else None,
                              primo_valido=ok.index[0].date() if len(ok) else None,prima_seduta=u.index[0].date(),
                              ultima_seduta=u.index[-1].date(),prima_scelta_F=(u[k].iloc[0]>0)))
    if labs:band(m,arr,labs,b)
for v,n in [(a,'allarmi'),(b,'bande_allarmi'),(c,'omissioni'),(e,'primo_cambio')]:save(v,n)
