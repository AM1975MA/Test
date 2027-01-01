"""TC11D, R, E. Scelte di chiusura e conti indipendenti. Nessuna etichetta entra nel piano."""
from motivo import *
from collections import defaultdict
main=['D_A','D_PC','D_best']; stress=main+['SoloP_A','DP5_A']+[prefix+'_'+act for prefix in ['T','F','F5','Due','N'] for act in actions]
def flags(v):
    ok=v.ok.values==1;f=v.F.values<=0;no=v.vetoP.values==0
    p=v.p.values>.5;good=v.valore_pb.values>0
    return {'T':ok,'SoloP':ok&no,'SoloS':ok&p,'SoloV':ok&good,'Due':ok&no&p,'N':ok&p&good,
        'D':ok&no&p&good,'F':ok&f,'F5':ok&f,'DF':ok&f&p&good,'DForza':ok&(v.vetoForza.values==0)&p&good,
        'D60':ok&no&(v.p.values>.6)&good,'DP5':ok&(v.vetoP5.values==0)&p&good,'SoloForza':ok&(v.vetoForza.values==0)}
def run_market(m):
    e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
    with zipfile.ZipFile(Path(sys.argv[1])/'Perseo_F13.zip') as ar:
        hl=pd.read_csv(ar.open('f13/rientri/mesi_forti.csv')).query("area==@m and regola=='H'").mese
    te=pd.read_parquet(P/'previsioni.parquet').query('area==@m')
    H=np.isin(months,hl);active=months>='2025-01';assert active.sum()==22
    ref0=base['2024_c1_Z']/fx; r0=np.diff(np.log(ref0[mo-ix]));strong=r0>=np.log(1.1);five=r0>=np.log(1.05)
    A0=int(np.flatnonzero(active)[0]);start=mo[A0]-ix
    np.testing.assert_allclose(np.expm1(r0[active]),te.query("eta==0 and azione=='A'").Z)
    rows=defaultdict(list);store={'d':d[ix:].to_numpy(),'fx':fx,'nomi':np.load(f'p09/{m}_piani.npz')['nomi']}
    ref={};sig={};dates=d[ix:];cache={}
    for sc in S:
        for rule in ['Z','I150']:
            y,o=sim(j,sc,rule)
            tok='2024_'+sc+'_'+rule
            np.testing.assert_array_equal(y,base[tok]);np.testing.assert_array_equal(o,base[tok+'_ordini'])
            ref[sc,rule]=y/fx
        sig[sc]=np.diff(np.log(ref[sc,'Z'][mo-ix]))
    def choices(age):
        choices={};scores=[]
        for i,k in enumerate(actions,1):
            v=te[(te.eta==age)&(te.azione==k)].sort_values('mese')
            assert np.array_equal(v.mese,months[active])
            for nm,mask in flags(v).items():choices[nm+'_'+k]=mask.astype(int)*i
            scores.append(np.where(choices['D_'+k]!=0,v.valore_pb,-np.inf))
        choices['D_best']=np.where(np.isfinite(np.max(scores,axis=0)),1+np.argmax(scores,axis=0),0)
        return choices
    def account(k,c,sc='c1',age=0,full=False,omit=(),rot=0):
        ids=j.copy();used=[]
        for u,act in enumerate(np.roll(c,rot),A0):
            if not act or u in omit:continue
            h=mo[u]-1;b=mo[u+1]
            if k.startswith('F5_'):b=h+6
            a=plan(h,b,age,actions[act-1])
            if a is not None:
                ids[h:b-1]=a;used.append(u)
        rule='I150' if k=='I150' else 'Z'
        key=sc,rule,ids[ix:].tobytes()
        if key not in cache:
            y,o=sim(ids,sc,rule);cache[key]=(y,o)
        y,o=cache[key];v=y/fx;z=ref[sc,'Z'];alt=ref[sc,'I150']
        if rule=='Z':np.testing.assert_array_equal(v[:start+1],z[:start+1])
        r=np.diff(np.log(v[mo-ix]));rz=sig[sc];dr=r-rz
        def cum(x):return 100*np.expm1(x.sum()) if len(x) else np.nan
        assert np.isclose(np.exp(r.sum())*1e4,v[-1])
        def segment(mask):
            f=mask&strong;g=mask&~strong;u=mask&five;best=np.flatnonzero(mask)[np.argsort(r0[mask])[-3:]]
            return dict(n_ord=g.sum(),ord_pct=cum(r[g]),n_forti=f.sum(),forti_pct=cum(r[f]),persi=(dr[f]<-1e-10).sum(),
                sotto10=(r[f]<np.log(1.1)-1e-10).sum(),min_forte_pp=100*np.min(np.exp(r[f])-np.exp(rz[f])) if f.any() else np.nan,
                n5=u.sum(),oltre5_pct=cum(r[u]),persi5=(dr[u]<-1e-10).sum(),sotto5=(r[u]<np.log(1.05)-1.e-10).sum(),
                resto5_pct=cum(r[mask&~five]),top3_pct=cum(r[best]),H_pct=cum(r[mask&H]),ord_vinti=(dr[g]>1e-10).sum(),ord_persi=(dr[g]<-1e-10).sum(),
                meglio_ord=int(dr[g].sum()>1e-10),vant_ord_senza3=cum(np.sort(dr[g])[:-3]),vant_senza3=cum(np.sort(dr[mask])[:-3]),
                congiunto=int(v[-1]>z[-1]+1e-7 and dr[g].sum()>1e-10 and dr[f].sum()>=-1e-10 and (dr[f]>=-1e-10).all()) if f.any() else np.nan)
        tags=dict(area=m,scenario=sc,metodo=k)
        info=dict(**tags,eta=age,scelte=len(used),saldo=v[-1],vsZ=v[-1]-z[-1],vsI=v[-1]-alt[-1],**segment(active),
            dd_pct=100*(v/np.maximum.accumulate(v)-1).min(),stallo=eta(v).max(),ordini=len(o),spese=np.sum(o['fee']/fx[o['day']-ix]))
        if full:
            err,mc,book=tc.audit(e,o,ix,y,sc,cap)
            prefix=sc+'_'+k
            store[prefix]=v;store[prefix+'_ordini']=o;store[prefix+'_piano']=ids[ix:];store[prefix+'_libro']=book
            rows['conti'].append(dict(**info,errore=err,cassa_min=mc,capitale_gennaio=v[start],r_attivo=100*(v[-1]/v[start]-1),
                **{'tot_'+j:b for j,b in segment(np.ones_like(active)).items()},hash_nav=hashlib.sha256(v.tobytes()).hexdigest()))
            for i,month in enumerate(months):
                rows['mesi'].append(dict(**tags,mese=month,azione=actions[c[i-A0]-1] if i in used else 'Z' if k!='I150' else 'I150',
                  attivo=int(active[i]),forte=int(strong[i]),Z5=int(five[i]),H=int(H[i]),nav=v[mo[i+1]-ix],r_pct=100*np.expm1(r[i]),vsZ_pp=100*(np.exp(r[i])-np.exp(rz[i]))))
        return info,used,v
    picks=choices(0);zero=np.zeros(22,int);picks={'Z':zero,'I150':zero,**picks}
    for sc in S:
        for k,c in picks.items():
            a,used,v=account(k,c,sc,full=True)
            if k in main:np.testing.assert_array_equal(v,ref[sc,'Z'])
            if k in stress:
                rows['eta_rosa'].append(a)
                if sc=='c1':
                    for r in range(22):
                        u=account(k,c,rot=r)[0]
                        rows['placebo'].append(dict(**u,rotazione=r))
                    pool={}
                    for i in used:
                        b=account(k,c,omit=(i,))[0]
                        pool[i]=a['saldo']-b['saldo']
                        rows['omissioni'].append(dict(**b,tipo='singola',rimossi=months[i],effetto_eur=pool[i]))
                    for n in (1,2,3):
                        if len(pool)<n:continue
                        best=sorted(pool,key=pool.get,reverse=True)[:n]
                        b=account(k,c,omit=best)[0]
                        rows['omissioni'].append(dict(**b,tipo='migliori'+str(n),rimossi=' '.join(months[best]),effetto_eur=a['saldo']-b['saldo']))
                    for nm,group in [('picchi',strong),('almeno5',five)]:
                        ids=[i for i in used if group[i]]
                        b=account(k,c,omit=ids)[0]
                        rows['omissioni'].append(dict(**b,tipo=nm,rimossi=' '.join(months[ids]),effetto_eur=a['saldo']-b['saldo']))
    print(m,'conti ok',len(cache),flush=True)
    np.savez_compressed(P/(m+'_conti.npz'),**store)
    # Correzione max-t simultanea fra regole, riferimenti e scenari entro area
    diff={};seen=set()
    for sc in S:
        for k in picks:
            if k in ('Z','I150'):continue
            for b in ['Z','I150']:
                v=store[sc+'_'+k];z=ref[sc,b];x=1.e4*np.diff(np.log(v[start:]/z[start:]))
                same=x.tobytes() in seen;seen.add(x.tobytes())
                if np.std(x)>1e-10:diff[sc,k,b,same]=x
    for L in (42,126):
        for (sc,k,b,same),mean,lo,hi,p,n in zip(diff,*bands(np.column_stack(list(diff.values())),L)):
            rows['bande'].append(dict(area=m,scenario=sc,metodo=k,rif=b,duplicato=int(same),blocco=L,pb_log_giorno=mean,inf=lo,sup=hi,p_max=p,n=n))
    for age in range(1,21):
        c=choices(age)
        for k in stress:
            for sc in S:rows['eta_rosa'].append(account(k,c[k],sc,age)[0])
    print(m,'stress ok',len(cache),flush=True)
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:res=list(pool.map(run_market,areas))
    for key in res[0]:write([row for a in res for row in a[key]],key)
    df=pd.DataFrame([r for a in res for r in a['eta_rosa']]);rows=[]
    for (m,k,sc),g in df.groupby(['area','metodo','scenario']):
        assert len(g)==21
        rows.append(dict(area=m,metodo=k,scenario=sc,saldo_mediano=g.saldo.median(),minimo=g.saldo.min(),massimo=g.saldo.max(),
          attivi=(g.scelte>0).sum(),batteZ=(g.vsZ>1e-7).sum(),batteI=(g.vsI>1e-7).sum(),ord=g.meglio_ord.sum(),
          sopra_entrambi_ord=((g.vsZ>1e-7)&(g.vsI>1e-7)&(g.meglio_ord==1)).sum(),preserva_ogni_picco=(g.persi==0).sum() if g.n_forti.max() else np.nan,
          congiunto=g.congiunto.sum(min_count=1),con_I=((g.congiunto==1)&(g.vsI>1e-7)).sum() if g.n_forti.max() else np.nan))
    write(rows,'robustezza')
