from regole import *
def run(m):
    t=Market(m);rows=defaultdict(list);dif={};state={'dates':t.d[t.ix:].to_numpy(),'fx':t.fx,'assets':np.load(f'p09/{m}_piani.npz')['nomi']}
    for k in ['Z','I150']+entries:
        rules=['-'] if k in ['Z','I150'] else lab
        sets={g:(t.decisions(k,g) if g!='-' else {}) for g in rules}
        for sc in S:
            f8=t.run(sets['F8M'],sc) if 'F8M' in sets else t.z[sc]
            for g,dec in sets.items():
                tag=dict(area=m,ingresso=k,regola=g,scenario=sc)
                v,o,book,err,cash,ids,W=t.run(dec,sc,'I150' if k=='I150' else 'Z',True)
                if g=='-':
                    np.testing.assert_array_equal(v,t.raw[sc+'_'+k])
                    np.testing.assert_array_equal(o,t.raw[sc+'_'+k+'_ordini'])
                if g in refs and k==dict(TR='F_PC',USA='SoloP_A',EU='T_A')[m]:
                    x=t.previous.query('eta==0 and scenario==@sc and prima==@n',local_dict={'sc':sc,'n':int(g[1])}).iloc[0]
                    np.testing.assert_allclose(v[-1],x.saldo,atol=1.e-6,rtol=0)
                    if g=='F8M':
                        with np.load('../t12/priv/estensione/'+m+'_conti.npz') as prev:
                            np.testing.assert_array_equal(v,prev[sc+'_'+k+'_F8M'])
                            np.testing.assert_array_equal(o,prev[sc+'_'+k+'_F8M_ordini'])
                label=sc+'_'+k+'_'+g
                for field,value in zip(['','_ordini','_libro','_piano','_pesi'],[v,o,book,ids[t.ix:],W[t.ix:]]):state[label+field]=value
                fees=np.sum(o['fee']/t.fx[o['day']-t.ix])
                rows['conti'].append(dict(**tag,cambi=len(dec),ordini=len(o),spese=fees,errore=err,cassa_min=cash,sha=hashlib.sha256(v.tobytes()).hexdigest(),**stats(t,v,sc,f8)))
                r=t.ret(v);a=t.rz[sc];p=t.strong
                for year,l in [('2025',slice(0,12)),('2026',slice(12,22))]:
                    b=r[l];z=a[l];q=p[l]
                    rows['anni'].append(dict(**tag,anno=year,ordinari=cp(b[~q]),dOrd=cp(b[~q])-cp(z[~q]),picchi=cp(b[q]),dPicchi=cp(b[q])-cp(z[q]),sotto=((b-z)[q]<-1e-10).sum() if q.any() else np.nan))
                for u,month in enumerate(t.names):
                    extra={'durata':0}
                    if u in dec:
                        h,pl,b=dec[u];l=len(pl);d=t.d
                        dt=lambda i:d[i].date() if i<len(d)-1 else ''
                        extra=dict(durata=l,decisione=dt(h),inizio=dt(h+S[sc][0]),primo=dt(h+np.flatnonzero(np.r_[np.min(b,axis=1)<1,True])[0]),segnale=dt(h+l),apertura=dt(h+l+S[sc][0]),quota_media=b.mean())
                    rows['mesi'].append(dict(**tag,mese=month,forte=int(p[u]),proprio=int(a[u]>=np.log(1.1)),unione=int(t.union[u]),**extra,
                        saldo=v[t.mt[u+1]],r_pct=100*np.expm1(r[u]),Z_pct=100*np.expm1(a[u]),vsZ_pp=100*(np.exp(r[u])-np.exp(a[u])),vsF8_pp=100*(np.exp(r[u])-np.exp(t.ret(f8)[u]))))
                if g!='-':
                    for c,other in [('Z',t.z[sc]),('I150',t.ib[sc])]:
                        diff=1e4*np.diff(np.log(v[t.mt[0]:]/other[t.mt[0]:]))
                        if diff.std()>1.e-10:dif[k,g,sc,c]=diff
    np.savez_compressed(PRIV/(m+'_conti.npz'),**state)
    for L in (42,126):
        for (k,g,sc,b),mu,lo,hi,p,n in zip(dif,*bands(np.column_stack(list(dif.values())),L)):
            rows['bande'].append(dict(area=m,ingresso=k,regola=g,scenario=sc,rif=b,blocco=L,media_pb=mu,inf=lo,sup=hi,p_max=p,n=n))
    print(m,t.count,flush=True)
    for k,a in rows.items():pd.DataFrame(a).to_parquet(PRIV/(m+'_'+k+'.parquet'),index=False)
    return list(rows)
def collect(keys):
    for k in keys:
        d=pd.concat([pd.read_parquet(PRIV/(m+'_'+k+'.parquet')) for m in areas],ignore_index=True)
        save(d,k)
        if k=='conti':
            save(d['area ingresso regola scenario cambi saldo vsZ vsI ordinari dOrd vsF8ord ord_sotto n picchi dPicchi sotto minimo dd stallo aggregato pieno rigoroso proprio_n proprio_sotto unione_sotto cinque_sotto'.split()],'sintesi')
            r=[]
            for (m,k,g),a in d[d.regola!='-'].groupby(['area','ingresso','regola']):
                for lag,b in [('2',a[a.scenario.str.endswith('2')]),('1+2',a)]:
                    r.append(dict(area=m,ingresso=k,regola=g,ritardo=lag,numero=len(b),**{x:b[x].sum(min_count=1) for x in ['saldo_ord','ord_F8','aggregato','pieno','rigoroso','unione_pieno','proprio_pieno','cinque_pieno']},peggiore=b.minimo.min(),meno_ordinari=b.dOrd.min(),min_F8=b.vsF8ord.min()))
            save(r,'incroci')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:keys=list(pool.map(run,areas))
    collect(keys[0])
