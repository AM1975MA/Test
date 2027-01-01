from common3 import *
def case(g):
    tag=key(m,g);rows=[]
    flags=cal[cal.gruppo==g].sort_values('mese').stallo.to_numpy()
    with np.load(D/'segnali'/f'{tag}.npz') as u:
        for i,(l,h) in enumerate(zip(mo,mo[1:])):
            if not flags[i]:continue
            k=int(u[f'{i}_A_K']);j=u[f'{i}_A_ids']
            budget=10000*fx[l-1]/k
            pc=e['pc'][l,j];op=e['op'][l,j];end=e['op'][h,j]
            def cap(t):return np.floor(.10*np.nan_to_num(np.minimum(e['med'][t,j],e['vol'][t,j])))
            want=np.floor(.95*budget/pc)
            qty=np.where(e['ok'][l,j]&(op<=pc*1.02),np.minimum(want,cap(l)),0)
            ok=(qty>0)&e['ok'][h,j]&(qty<=cap(h))
            div=e['div'][l+1:h+1,j].sum(0)
            value=budget+np.where(qty>0,qty*(end*(1-.0015)+div-op*(1+.0015))-2,0.)
            ret=100*(value/budget*fx[l]/fx[h]-1)
            assert np.isfinite(ret).all() and (value>0).all()
            assert np.min(budget-np.where(qty>0,qty*op*1.0015+1,0.))>=-1.e-9
            selected=ok[:k].all()
            limit=ok.sum()>=k
            valid=limit and selected
            rows.append(dict(area=m,gruppo=g,mese=d[l].strftime('%Y-%m'),K=k,candidati=len(j),eseguiti=ok.sum(),acquisti=(qty>0).sum(),uscite_mancate=((qty>0)&~ok).sum(),scelti_ok=ok[:k].sum(),completo=int(valid),media=ret[ok].mean() if valid else np.nan,scelta=ret[:k].mean() if valid else np.nan,migliori=np.sort(ret[ok])[-k:].mean() if valid else np.nan,esito_teorico=ret[:k].mean()))
    return rows
if __name__=='__main__':
    data=pd.read_parquet(D/'date.parquet')
    rows=[]
    for m in AREAS:
        e,d,names,fx=loadmk(m);mo=e['mo'][24:]
        cal=data[data.area==m]
        for b in poolrun(case,G,5):rows+=b
        del e
    t=pd.DataFrame(rows);t['periodo']=t.mese.map(typ)
    t.to_parquet(D/'opportunita.parquet',index=False)
    save3(t[t.gruppo=='FULL'],'opportunita_mese')
    su=[]
    for (m,g,p),a in t.groupby(['area','gruppo','periodo']):
        u=a[a.completo==1];v=u.migliori-u.media
        su.append(dict(area=m,gruppo=g,periodo=p,n=len(a),comparabili=len(u),candidati=a.candidati.sum(),eseguiti=a.eseguiti.sum(),media=u.media.mean(),scelta=u.scelta.mean(),migliori=u.migliori.mean(),cattura=100*(u.scelta-u.media).sum()/v.sum() if v.sum()>1.e-10 else np.nan,esito_teorico=a.esito_teorico.mean()))
    f=pd.DataFrame(su);save3(f,'opportunita')
    print(f[f.gruppo=='FULL'].round(3).to_string(index=False))
