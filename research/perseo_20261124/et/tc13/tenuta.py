from esecuzione import *
def selected(m):return ('F_PC','Conferma') if m=='USA' else ('F_A','Progressivo_debole')
def verify(m):
    t=Market(m);ctrl=Control(len(t.d));go=engine(m,execplan=ctrl);ref=t.go;k,g=selected(m)
    data=[];book={};diff={}
    for age,amount in [(0,9000),(0,11000)]+[(i,10000) for i in range(21)]:
        t.si={};t.cap=round(amount*t.fx[0],2);t.go=ref
        t.z={s:ref(t.j,s,'Z',t.ix,t.cap)[0]/t.fx for s in S};t.rz={s:t.ret(t.z[s]) for s in S}
        t.ib={s:ref(t.j,s,'I150',t.ix,t.cap)[0]/t.fx for s in S}
        dec=t.decisions(k,g,age);ctrl.set('9600',dec)
        anchor=t.decisions(k,'F8M',age);orig=t.decisions('F_PC','F8M',age)
        def run(x):
            ids,W=t.compose(x)
            y,o,*_=go(ids,s,'Z',t.ix,t.cap,W)
            err,mn,_=tc.audit(t.e,o,t.ix,y,s,t.cap)
            return y/t.fx,o,err,mn
        for s in S:
            f8=t.run(anchor,s);orig8=t.run(orig,s)
            v,o,err,mn=run(dec);z,oz,e2,m2=run({})
            if not age and amount==10000:
                with np.load(PRIV/(m+'_E.npz')) as x:
                    label=k+'_'+g+'_9600_'+s
                    for a,b in [('',v),('_Zmod',z),('_ordini',o),('_Zmod_ordini',oz)]:np.testing.assert_array_equal(x[label+a],b)
                for tag,bs in [('Z',t.z[s]),('Z96',z),('F8M',f8)]:
                    diff[s,tag]=1e4*np.diff(np.log(v[t.mt[0]:]/bs[t.mt[0]:]))
            y=t.ret(v);a=t.ret(z);p=t.strong if t.strong.any() else t.rz[s]>=np.log(1.1);d=y-a
            r=stats(t,v,s,f8);key=f'{age}_{amount}_{s}'
            for suffix,val in [('',v),('_Zmod',z),('_ordini',o),('_Zmod_ordini',oz)]:book[key+suffix]=val
            data.append(dict(area=m,ingresso=k,regola=g,esecuzione=9600,scenario=s,capitale=amount,eta=age,cambi=len(dec),**r,
                 errore=max(err,e2),cassa_min=min(mn,m2),saldo_Z=t.z[s][-1],vsZmod=v[-1]-z[-1],vsPC8=cp(y[~p])-cp(t.ret(orig8)[~p]),dOrd_mod=cp(y[~p])-cp(a[~p]),
                 persi_mod=(d[p]<-1e-10).sum() if p.any() else np.nan,ogni_mod=int((d[p]>=-1e-10).all() and d[p].sum()>=-1e-10) if p.any() else np.nan,
                 comp_Z=cp(t.rz[s][~p]),comp_alt=cp(y[~p]),comp_F8=cp(t.ret(f8)[~p]),comp_Zmod=cp(a[~p]),min_pp=100*min(np.exp(y[p])-np.exp(t.rz[s][p])) if p.any() else np.nan))
    rows=[]
    for L in (42,126):
        for (sc,b),mu,lo,hi,p,n in zip(diff,*bands(np.column_stack(list(diff.values())),L)):
            rows.append(dict(area=m,ingresso=k,regola=g,scenario=sc,rif=b,blocco=L,media_pb=mu,inf=lo,sup=hi,p_max=p,n=n))
    np.savez_compressed(PRIV/(m+'_scelti.npz'),**book)
    print(m,len(data),flush=True)
    return data,rows
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(verify,areas))
    for j,k in enumerate(['tenuta','bande_E']):save([row for city in r for row in city[j]],k)
    f=pd.read_csv(OUT/'tenuta.csv')
    rows=[]
    for m in areas:
        for lag in (1,2):
            z=f[(f.area==m)&(f.scenario.str.endswith(str(lag)))&(f.capitale==10000)]
            pre='proprio_' if m=='EU' else ''
            rows.append(dict(area=m,ritardo=lag,n=len(z),**{x:z[pre+x].sum(min_count=1) for x in ('ogni','pieno','rigoroso','saldo_ord')},tutti_Zmod=z.ogni_mod.sum(min_count=1),minimo=z.min_pp.min(),ord_min=(z.comp_alt-z.comp_Z).min(),ord_vsF8_min=(z.comp_alt-z.comp_F8).min(),saldo_min=z.vsZ.min(),vsZmod_min=z.vsZmod.min()))
    save(rows,'tenuta_sintesi')
