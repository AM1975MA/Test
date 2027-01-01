from calcolo import *
more={'TR':['F8M_debole','Voti_debole'],'USA':['Unanime'],'EU':['Rapido']}
def robust(m):
    t=Market(m);rows=defaultdict(list)
    main=pd.read_csv(OUT/'conti.csv').query("area==@m")
    for k in (['F_PC','F_A'] if m=='EU' else ['F_PC']):
        rules=list(dict.fromkeys(primary+refs+['Scala7','Scala9','Primo']+more[m])) if k=='F_PC' else ['F8M','Progressivo_debole']
        for age in range(21):
            sets={g:t.decisions(k,g,age) for g in rules}
            for sc in S:
                f8=t.run(sets['F8M'],sc)
                for g,dec in sets.items():
                    tag=dict(area=m,ingresso=k,regola=g,scenario=sc,eta=age)
                    v=t.run(dec,sc)
                    rows['eta'].append(dict(**tag,cambi=len(dec),**stats(t,v,sc,f8)))
                    if age:continue
                    p=main[(main.ingresso==k)&(main.regola==g)&(main.scenario==sc)].iloc[0]
                    assert hashlib.sha256(v.tobytes()).hexdigest()==p.sha
                    if g in primary+more[m] or k=='F_A':
                        for delta in [-1,0,1]:
                            dec2=t.decisions(k,g,age,delta)
                            q=t.run(dec2,sc)
                            if not delta:np.testing.assert_array_equal(q,v)
                            rows['spostamento'].append(dict(**tag,shift=delta,**stats(t,q,sc,f8)))
                        def omit(keys,label):
                            q=t.run({u:h for u,h in dec.items() if u not in keys},sc)
                            rows['omissioni'].append(dict(**tag,tipo=label,mesi=' '.join(t.names[keys]),effetto=v[-1]-q[-1],**stats(t,q,sc,f8)))
                            return v[-1]-q[-1]
                        gains={u:omit([u],'singola') for u in dec}
                        for n in range(1,min(3,len(gains))+1):
                            omit(sorted(gains,key=gains.get,reverse=True)[:n],'migliori'+str(n))
                        # Confronto tra la storia di conto e un solo cambio sullo stato Z all'inizio.
                        for u,h in enumerate(t.mm[:-1]-1):
                            iso={u:dec[u]} if u in dec else {}
                            q=t.run(iso,sc);np.testing.assert_array_equal(q[:t.mt[u]+1],t.z[sc][:t.mt[u]+1])
                            delta=lambda val:100*(np.exp(t.ret(val)[u])-np.exp(t.rz[sc][u]))
                            rows['isolati'].append(dict(**tag,mese=t.names[u],cambio=int(u in dec),picco=int(t.strong[u]),proprio=int(t.rz[sc][u]>=np.log(1.1)),continuo=delta(v),isolato=delta(q),storia=delta(v)-delta(q)))
    for k,a in rows.items():pd.DataFrame(a).to_parquet(PRIV/(m+'_'+k+'.parquet'),index=False)
    print(m,t.count,flush=True)
    return list(rows)
def aggregate():
    a=pd.read_csv(OUT/'eta.csv');rows=[]
    for tags,b in a.groupby(['area','ingresso','regola']):
        for lag,h in [('1',b[b.scenario.str.endswith('1')]),('2',b[b.scenario.str.endswith('2')]),('tutti',b)]:
            assert len(h) in (42,84)
            rows.append(dict(zip(['area','ingresso','regola'],tags))|dict(ritardo=lag,n=len(h),saldo_due_ord=((h.saldo_ord==1)&(h.vsI>1e-7)).sum(),
                 **{k:h[k].sum(min_count=1) for k in ('saldo_ord','ord_F8','aggregato','ogni','pieno','rigoroso','proprio_pieno','unione_pieno','cinque_pieno')},
                 peggiore=h.minimo.min(),mediano=h.minimo.median() if h.minimo.notna().any() else np.nan,min_ord=h.dOrd.min(),min_vsF8=h.vsF8ord.min()))
    save(rows,'robustezza')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:keys=list(pool.map(robust,areas))
    collect(keys[0]);aggregate()
