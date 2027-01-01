"""TC12. Run inside base/ as documented. Inputs are unchanged TC11 archives."""
import sys
sys.path.insert(0,'../t11')
from motivo import *
from collections import defaultdict
R=Path('../t12/out');P=Path('../t12/priv')
for path in [R,P]:path.mkdir(parents=True,exist_ok=True)
entry=['F_PC','SoloP_A','T_A']
focus=dict(zip(areas,entry))
core=['M','D05','F21','REL5']
rules=core+[f'D{i:02}' for i in range(1,22) if i!=5]+['M2','ABS5','DUE','REL3','CONF','POS','LIM','GRAD']
def save(v,k):pd.DataFrame(v).to_csv(R/(k+'.csv'),index=False,float_format='%.12g')
def compound(x):return np.expm1(x.sum())*100 if len(x) else np.nan
ext='estendi' in sys.argv
if ext:
    R=R/'estensione';P=P/'estensione'
    for b in [R,P]:b.mkdir(exist_ok=True)
    core=['M','D05','D06','D07','D08','D09','D14','D15','D16','M2','F8','R8','F8M','R8M','F8S','R8S']
def calc(m):
    chosen=([focus[m]]+(['SoloP_A'] if m=='TR' else [])) if ext else entry
    e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
    act=months>='2025-01';mm=mo[9:];mt=mm-ix;names=months[act];start=mt[0]
    assert len(names)==22 and mt[-1]==len(fx)-1
    rows=defaultdict(list)
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        t=pd.DatetimeIndex(raw['dates']).get_indexer(d);assert t.min()>=0 and np.all(np.diff(t)==1)
        c=raw['close'][t]
    r=np.where((c[1:]>0)&(c[:-1]>0),(c[1:]+e['div'][1:])/c[:-1]-1,np.nan)
    lr=pd.DataFrame(np.vstack([r[0]*np.nan,np.log1p(np.clip(r,-.4,.4))]))
    rr={n:np.pad(np.nan_to_num(np.expm1(lr.rolling(n,min_periods=max(3,int(.8*n))).sum().values)),((0,0),(0,2))) for n in (3,5)}
    x=pd.read_parquet('p10/caratteristiche.parquet',columns=['data','area','rialzi','etf5']).query('area==@m').reset_index(drop=True)
    assert np.all(x.data==d)
    f=x.rialzi.values;z5=x.etf5.values
    te=pd.read_parquet('p11/previsioni.parquet',columns=['area','azione','eta','mese','stima','ok','vetoP','F']).query('area==@m')
    ref={};cache={};store={'dates':d[ix:].to_numpy(),'fx':fx,'assets':np.load(f'p09/{m}_piani.npz')['nomi']}
    prev=np.load(f'p11/{m}_conti.npz')
    def simulate(ids,sc,rule='Z'):
        key=sc,rule,ids[start+ix-1:].tobytes()
        if key not in cache:
            y,o=sim(ids,sc,rule);cache[key]=(y/fx,o)
        return cache[key]
    def delta(v):return np.diff(np.log(v[mt]))
    for sc in S:
        for a in ('Z','I150'):
            v,o=simulate(j,sc,a);ref[sc,a]=v
            np.testing.assert_array_equal(v,prev[sc+'_'+a])
            np.testing.assert_array_equal(o,prev[sc+'_'+a+'_ordini'])
    r0=delta(ref['c1','Z']);strong=r0>=np.log(1.1);five=r0>=np.log(1.05);top=np.argsort(r0)[-3:]
    def schedules(age,k,which):
        aa=k.split('_')[-1];t=te[(te.eta==age)&(te.azione==aa)].sort_values('mese')
        assert np.array_equal(t.mese,names) and np.array_equal(t.stima,d[mm[:-1]-1])
        np.testing.assert_allclose(t.F,f[mm[:-1]-1])
        allow=t.ok.to_numpy()==1
        if k=='F_PC':allow &=t.F.values<=0
        if k=='SoloP_A':allow &=t.vetoP.values==0
        decisions={g:{} for g in which}
        for u in np.flatnonzero(allow):
            h=mm[u]-1;b=mm[u+1];sl=slice(h,b-1);a=plan(h,b,age,aa);assert a is not None
            n=len(a);ind=np.arange(h,b-1)[:,None];wt=w[sl]
            def val(n,ids):return (rr[n][ind,ids]*wt).sum(1)
            np.testing.assert_allclose(val(5,j[sl]),z5[sl],atol=1.e-10)
            lead={v:val(v,j[sl])-val(v,a) for v in rr}
            def first(mask):return next((i for i in range(1,n) if mask[i]),n)
            rel=lead[5]>1.e-12;pos=z5[sl]>0;freq=f[sl]>0
            dates={'M':n,'M2':n-2,'F21':first(freq),'ABS5':first(pos),'DUE':first(freq&pos),
                'REL5':first(rel),'REL3':first(lead[3]>1.e-12),'POS':first(rel&pos),
                'CONF':first(rel&np.r_[False,False,rel[1:-1]]),'LIM':min(5,first(rel)),'GRAD':first(rel)}
            for label,check in [('F8',freq),('R8',rel)]:
                day=next((i for i in range(8,n) if check[i]),n)
                dates[label]=min(15,day)
                dates[label+'M']=min(n-2,day)
                dates[label+'S']=8 if check[8] else 15
            for g in which:
                l=dates[g] if g in dates else min(n,int(g[1:]))
                ids=a[:l].copy()
                if g=='GRAD' and aa=='PC' and l<n:
                    # For two further decisions retain one non-duplicate PC name as second.
                    extra=a[l:l+2].copy()
                    for i,pair in enumerate(extra,l):
                        pair[0]=j[h+i,0]
                        if wt[i,1]>0 and pair[1]==pair[0]:pair[1]=a[i,0]
                    ids=np.vstack([ids,extra])
                z=len(ids)
                assert 1<=z<=n and not np.any((ids[:,0]==ids[:,1])&(wt[:z,1]>0))
                decisions[g][u]=(h,ids,l)
        return decisions
    def make(dec,omit=()):
        ids=j.copy()
        for u,(h,a,_) in dec.items():
            if u not in omit:ids[h:h+len(a)]=a
        return ids
    def info(v,sc):
        z=ref[sc,'Z'];rz=delta(z);y=delta(v);dl=y-rz;v0=v[-1]-z[-1]
        def metrics(a):
            p=dl[a];o=dl[~a];ok=int(v0>1.e-7 and o.sum()>1.e-10)
            return dict(n_ord=(~a).sum(),ord_pct=compound(y[~a]),n_forti=a.sum(),forti_pct=compound(y[a]),
               ord_diff=compound(y[~a])-compound(rz[~a]),forti_diff=compound(y[a])-compound(rz[a]),
               vinti=(o>1.e-10).sum(),persi=(p< -1.e-10).sum() if len(p) else np.nan,
               min_pp=100*np.min(np.exp(y[a])-np.exp(rz[a])) if len(p) else np.nan,
               saldo_ord=ok,aggregato=int(ok and p.sum()>=-1.e-10) if len(p) else np.nan,
               pieno=int(ok and (p>=-1.e-10).all() and p.sum()>=-1.e-10) if len(p) else np.nan)
        return dict(saldo=v[-1],vsZ=v0,vsI=v[-1]-ref[sc,'I150'][-1],**metrics(strong),
            **{'proprio_'+a:b for a,b in metrics(rz>=np.log(1.1)).items()},
            **{'cinque_'+a:b for a,b in metrics(five).items()},top3=compound(y[top]),top3_diff=compound(y[top])-compound(rz[top]),
            dd_pct=100*(v/np.maximum.accumulate(v)-1).min(),stallo=eta(v).max(),attivo_pct=100*(v[-1]/v[start]-1))
    diff={};full={}
    def run(k,g,dec,sc,age=0,main=False):
        ids=make(dec);v,o=simulate(ids,sc,'I150' if k=='I150' else 'Z')
        z=ref[sc,'Z'];tag=dict(area=m,ingresso=k,rientro=g,scenario=sc)
        res=dict(**tag,eta=age,cambi=len(dec),durata=np.mean([len(a) for h,a,l in dec.values()]) if dec else 0,**info(v,sc))
        if not main:return res
        name=sc+'_'+k+'_'+g
        chk=k in ['Z','I150'] or g=='M' or (k=='F_PC' and g=='D05')
        if chk:
            tok=sc+'_'+('F5_PC' if g=='D05' else k)
            np.testing.assert_array_equal(v,prev[tok]);np.testing.assert_array_equal(o,prev[tok+'_ordini'])
        if k!='I150':np.testing.assert_array_equal(v[:start+1],z[:start+1])
        err,mincash,book=tc.audit(e,o,ix,v*fx,sc,cap)
        store[name]=v;store[name+'_ordini']=o;store[name+'_piano']=ids[ix:];store[name+'_libro']=book
        rows['conti'].append(dict(**res,ordini=len(o),spese=np.sum(o['fee']/fx[o['day']-ix]),errore=err,cassa_min=mincash,replica11=int(chk),sha=hashlib.sha256(v.tobytes()).hexdigest()))
        full[k,g,sc]=v
        for u,month in enumerate(names):
            h=mm[u]-1
            if u in dec:
                _,a,l=dec[u];b=h+len(a);k0=b+S[sc][0]
                date=lambda i:d[i].date() if i<len(d)-1 else None
                r=dict(durata=len(a),primo=l,decisione=d[h].date(),inizio=date(h+S[sc][0]),segnale=d[b].date(),
                  apertura=date(k0),nuova_scelta=int(b==mm[u+1]-1 and u+1 in dec),
                  F=f[b],forza=z5[b])
            else:r=dict(durata=0)
            rows['mesi'].append(dict(**tag,mese=month,forte=int(strong[u]),oltre5=int(five[u]),**r,
                saldo=v[mt[u+1]],r_pct=100*np.expm1(delta(v)[u]),Z_pct=100*np.expm1(delta(z)[u]),vsZ_pp=100*(np.exp(delta(v)[u])-np.exp(delta(z)[u]))))
        if k in entry:
            for comp in ['Z','I150']:
                a1=1.e4*np.diff(np.log(v[start:]/ref[sc,comp][start:]))
                if a1.std()>1.e-10:diff[k,g,sc,comp]=a1
        return res
    for sc in S:
        for k in ('Z','I150'):run(k,'-',{},sc,main=True)
    sets={}
    for k in chosen:
        gs=core if ext else (rules if k=='F_PC' else rules[:-1])
        sets[k]=schedules(0,k,gs)
        for g,dec in sets[k].items():
            for sc in S:
                res=run(k,g,dec,sc,main=True)
                if g in core:rows['eta_rosa'].append(res)
    np.savez_compressed(P/(m+'_conti.npz'),**store)
    print(m,'conti e controlli completati',len(cache),flush=True)
    for L in (42,126):
        for (k,g,sc,b),mu,lo,hi,p,n in zip(diff,*bands(np.column_stack(list(diff.values())),L)):
            rows['bande'].append(dict(area=m,ingresso=k,rientro=g,scenario=sc,rif=b,blocco=L,media_pb=mu,inf=lo,sup=hi,p_max=p,n=n))
    for age in range(1,21):
        for k in chosen:
            for g,dec in schedules(age,k,core).items():
                for sc in S:rows['eta_rosa'].append(run(k,g,dec,sc,age))
    print(m,'21 età completate',len(cache),flush=True)
    # Isolated changes versus exactly the same account up to the decision.
    def holdings(o,t):
        a=o[o['day']<t]
        return np.bincount(a['id'],a['qty'],minlength=len(c[0]))
    def dist(v,o,z,oz,t):
        price=np.nan_to_num(e['op'][t])/fx[t-ix]
        dw=price*(holdings(o,t)/v[t-ix]-holdings(oz,t)/z[t-ix])
        return (np.abs(dw).sum()+abs(dw.sum()))*50
    for k in chosen:
        for g in core:
            dec=sets[k][g]
            for sc in S:
                z,oz=simulate(j,sc);nav=full[k,g,sc];tag=dict(area=m,ingresso=k,rientro=g,scenario=sc)
                hits={}
                for u,(h,a,l) in dec.items():
                    n=names[u];beg=h+S[sc][0];ret=beg+len(a)
                    v,o=simulate(make({u:dec[u]}),sc)
                    np.testing.assert_array_equal(v[:beg-ix+1],z[:beg-ix+1])
                    def bp(t):return 1e4*(v[t-ix]-z[t-ix])/z[beg-ix] if t<len(d) else np.nan
                    def fee(orders,t): 
                        sel=(orders['day']>=ret)&(orders['day']<t)
                        return np.sum(orders['fee'][sel]/fx[orders['day'][sel]-ix])
                    steps=[dist(v,o,z,oz,t) for t in range(ret,min(ret+6,len(d)))]
                    first=next((i for i,gap in enumerate(steps) if gap<=2),None)
                    rows['rientri'].append(dict(**tag,mese=n,forte=int(strong[u]),durata=len(a),a_rientro_pb=bp(ret),dopo1_pb=bp(ret+1),dopo2_pb=bp(ret+2),
                      dopo5_pb=bp(ret+5),coda_pb=bp(ret+5)-bp(ret),delta_mese_pb=bp(mm[u+1]),gap0_pp=steps[0] if steps else np.nan,
                      gap5_pp=steps[5] if len(steps)>5 else np.nan,entro2=first,
                      spese5_eur=fee(o,ret+5)-fee(oz,ret+5) if len(steps)>5 else np.nan,
                      ordini5=np.sum((o['day']>=ret)&(o['day']<ret+5)) if len(steps)>5 else np.nan))
                    def omit(removed,label):
                        y,_=simulate(make(dec,removed),sc)
                        rows['omissioni'].append(dict(**tag,tipo=label,mesi=' '.join(names[list(removed)]),effetto_eur=nav[-1]-y[-1],**info(y,sc)))
                        return nav[-1]-y[-1]
                    hits[u]=omit([u],'singola')
                for num in (1,2,3):
                    if len(hits)>=num:omit(sorted(hits,key=hits.get,reverse=True)[:num],'migliori'+str(num))
    if ext:
        # Shift just one decision boundary. All other weights and signals retain their base lag.
        for k in chosen:
            for g in ['M','D05','D06','D08','D15','M2']:
                dec=sets[k][g]
                for sc in ['c1','s1']:
                    for late_in,late_out in [(0,0),(1,0),(0,1),(1,1)]:
                        ids=j.copy()
                        for u,(h,a,l) in dec.items():
                            extended=plan(h,h+l+2,0,k.split('_')[-1])
                            b=h+l+late_out
                            if u+1 in dec:b=min(b,mm[u+1]-1+late_in)
                            ids[h+late_in:b]=extended[late_in:b-h]
                        v,o=simulate(ids,sc)
                        if not late_in and not late_out:np.testing.assert_array_equal(v,full[k,g,sc])
                        rows['confini'].append(dict(area=m,ingresso=k,rientro=g,scenario=sc,lag_in=1+late_in,lag_out=1+late_out,**info(v,sc)))
        if m=='TR':
            for sc in S:
                for g in ['M','D05','D06','D08','D15','M2','Z']:
                    name=sc+('_F_PC_'+g if g!='Z' else '_Z_-')
                    y=store[name];o=store[name+'_ordini'];book=store[name+'_libro']
                    z,oz=simulate(j,sc)
                    for t in range(mm[15],mm[17]):
                        trades=o[o['day']==t];ix0=t-ix
                        cash=book[ix0,0]-np.sum(trades['qty']*trades['price']+trades['fee'])
                        qty=holdings(o,t+1)
                        value=(qty*np.nan_to_num(c[t])).sum()
                        deployed=value/(cash+value)
                        rows['aprile'].append(dict(area=m,scenario=sc,rientro=g,giorno=d[t].date(),investito_chiusura=100*deployed,
                          investito_apertura=100*book[ix0,2]/(y[ix0]*fx[ix0]),gap_apertura_pp=dist(y,o,z,oz,t),
                          rendimento_al_giorno_seguente=100*(y[ix0+1]/y[ix0]-1),Z_al_giorno_seguente=100*(z[ix0+1]/z[ix0]-1),
                          saldo_apertura=y[ix0],operazioni=len(trades),stop=int(trades['stop'].sum())))
    print(m,'isolamenti completati',len(cache),flush=True)
    for k,v in rows.items():pd.DataFrame(v).to_parquet(P/(m+'_'+k+'.parquet'),index=False)
    return list(rows)
def join(k):return pd.concat([pd.read_parquet(P/(m+'_'+k+'.parquet')) for m in areas],ignore_index=True)
def collect(keys):
    for k in keys:
        save(pd.read_parquet(P/'TR_aprile.parquet') if k=='aprile' else join(k),k)
    if not ext:
        cols='area ingresso rientro scenario cambi durata saldo vsZ vsI ord_pct forti_pct persi min_pp dd_pct stallo aggregato pieno proprio_n_forti proprio_aggregato cinque_ord_pct cinque_forti_pct cinque_persi cinque_aggregato'.split()
        pd.read_csv(R/'conti.csv')[cols].to_csv(R/'sintesi.csv',index=False,float_format='%.10g')
    df=join('eta_rosa');a=[]
    for tags,b in df.groupby(['area','ingresso','rientro','scenario']):
        assert len(b)==21 and b.eta.nunique()==21
        a.append(dict(zip(['area','ingresso','rientro','scenario'],tags))|dict(n=len(b),sopraZ=(b.vsZ>1e-7).sum(),
          sopra_due_ord=((b.vsI>1e-7)&(b.saldo_ord==1)).sum(),ord=(b.ord_diff>1e-8).sum(),saldo_ord=b.saldo_ord.sum(),
          aggregato=b.aggregato.sum(min_count=1),pieno=b.pieno.sum(min_count=1),soglia5=b.cinque_aggregato.sum(min_count=1),
          minimo=b.saldo.min(),mediano=b.saldo.median(),massimo=b.saldo.max()))
    save(a,'robustezza')
    t=join('rientri');r=[]
    for tags,g in t.groupby(['area','ingresso','rientro','scenario']):
        b=g[g.dopo5_pb.notna()]
        r.append(dict(zip(['area','ingresso','rientro','scenario'],tags))|dict(n=len(g),completi=len(b),prima_pb=b.a_rientro_pb.mean(),dopo_pb=b.dopo5_pb.mean(),
          coda_pb=b.coda_pb.mean(),coda_mediana_pb=b.coda_pb.median(),gap_ancora_oltre2=(b.gap5_pp>2).sum(),spese_extra_eur=b.spese5_eur.mean()))
    save(r,'coda')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:keys=list(pool.map(calc,areas))
    collect(keys[0])
