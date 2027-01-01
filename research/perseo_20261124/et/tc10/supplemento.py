"""TC10F. Analisi di sensibilità post hoc. Eliminare una scelta richiede una nuova simulazione."""
from conti import *
def esegui(m):
    e,d,ix,names,j,w,q,run,env=motore(m)
    with np.load(P/f'{m}_conti.npz') as z:base=dict(z)
    with np.load(f'p09/{m}_conti.npz') as z:prev=dict(z)
    fx=base['fx2024'];cap=round(1e4*fx[0],2);dates=d[ix:]
    mo=np.flatnonzero(~dates.to_period('M').duplicated())
    months=dates[mo[:-1]].strftime('%Y-%m')
    target=np.diff(np.log((base['2024_c1_Z']/fx)[mo]))>=np.log(1.1)
    nxt=d[np.minimum(np.arange(len(d))+1,len(d)-1)].strftime('%Y-%m')
    est=pd.read_csv(P/'stime.csv').query("area==@m and mese>='2024-04' and obiettivo=='su10' and modello=='insieme' and anticipo==0").sort_values('mese')
    h=d.get_indexer(pd.to_datetime(est.stima))
    score=pd.read_parquet(P/'caratteristiche.parquet').query("area==@m").rialzi.to_numpy()
    flag=score[h]>0
    def mask(al):
        return np.isin(nxt,months[al])&(np.arange(len(d))>=ix)
    np.testing.assert_array_equal(mask(flag),base['gate_F'])
    s=pd.read_parquet(f'p09/{m}_segnali.parquet')
    sg={h:{k:u.sort_values(['freq','j'],ascending=[False,True]).j.to_numpy()[:2] for k in ('PC','P','PM','C')}|{'size':len(u)}
        for h,u in s[s.alto].groupby('h') if len(u)>=3}
    plans=[tc.planner(d,ix,j,w,sg,off)[0]['PC'] for off in range(21)]
    np.testing.assert_array_equal(plans[0],base['PC'])
    detail=[];ci=[];attr=[];diff={};conf=[]
    for sc in S:
        ref=base[f'2024_{sc}_Z']/fx;ir=base[f'2024_{sc}_I150']/fx
        zr=np.diff(np.log(ref[mo]));fr=np.diff(np.log((base[f'2024_{sc}_F']/fx)[mo]))
        def sim(al=flag,off=0,rule='Z',tag='fase',var='0',second=False,keep=False):
            pc=plans[off]
            if second:
                a=j.copy()
                same=pc[:,0]==j[:,0]
                a[:,1]=np.where((w[:,1]>0)&(pc!=j).any(1),np.where(same,pc[:,1],pc[:,0]),j[:,1])
                # Un ciclo può coincidere integralmente con i due nomi Z. Allora il secondo resta invariato.
                pc=a
            ids=np.where(mask(al)[:,None],j,pc)
            y,o,*_=run(ids,sc,rule,ix,cap)
            err,_,_=tc.audit(e,o,ix,y,sc,cap)
            a=y/fx;rr=np.diff(np.log(a[mo]))
            if rule=='Z' and not off and np.array_equal(al,flag):
                np.testing.assert_array_equal(y,base[f'2024_{sc}_'+('FA' if second else 'F')])
            summary=dict(area=m,scenario=sc,prova=tag,variante=var,allarmi=al.sum(),centri=(al&target).sum(),
                  saldo=a[-1],vsZ=a[-1]-ref[-1],vsI=a[-1]-ir[-1],vsF=a[-1]-base[f'2024_{sc}_F'][-1]/fx[-1],
                  ordinari=pct(rr[~target]),forti=pct(rr[target]),ordZ=pct(zr[~target]),fortiZ=pct(zr[target]),
                  tutti_sopra=int((rr[target]>=np.log(1.1)).sum()),preservati=int((rr[target]>=zr[target]-1e-10).sum()),
                  guadagna_ordinari=int(pct(rr[~target])>pct(zr[~target])+1e-8),dd=100*np.min(a/np.maximum.accumulate(a)-1),
                  stallo=eta(a).max(),errore=err)
            if keep:
                for k,rf in [('Z',ref),('I150',ir)]:diff[sc,tag,k]=1.e4*np.diff(np.log(a/rf))
            detail.append(summary)
            return summary
        regular=sim(keep=True)
        for t in range(1,21):sim(off=t,var=str(t))
        sim(rule='I150',tag='FsuI150',keep=True);sim(second=True,tag='FA',keep=True)
        for lag in (1,5,10):sim(score[h-lag]>0,tag=f'prima{lag}',keep=True)
        for yes in [True,False]:
            for hit in [True,False]:
                sel=(flag==yes)&(target==hit)
                attr.append(dict(area=m,scenario=sc,allarme=int(yes),evento=int(hit),mesi=' '.join(months[sel]),n=sel.sum(),
                                  F=pct(fr[sel]),Z=pct(zr[sel]),relativo=pct((fr-zr)[sel])))
        # Il controllo con calendario traslato usa le decisioni future solo come placebo.
        for r in range(1,31):sim(np.roll(flag,r),tag='traslazione',var=str(r))
        skipped=[]
        for i in np.flatnonzero(~flag):
            alt=flag.copy();alt[i]=True
            ct=sim(alt,tag='omissione',var=months[i])
            skipped.append((ct['vsF'],i))
        for k in [2,3]:
            if k>len(skipped):continue
            worst=[t for _,t in sorted(skipped)[:k]]
            alt=flag.copy();alt[worst]=True
            sim(alt,tag='omissione'+str(k),var=' '.join(months[worst]))
        for days in [0,1,5,10]:
            alt=score[h-days]>0
            without=(alt!=flag).sum()
            conf.append(dict(area=m,scenario=sc,anticipo=days,cambi=without,centri=(alt&target).sum(),falsi=(alt&~target).sum(),n=target.sum()))
        print(m,sc,flush=True)
    for L in [42,126]:
        for (sc,k,rf),mu,lo,hi,pv,num in zip(diff,*bands(np.column_stack(list(diff.values())),L)):
            ci.append(dict(area=m,scenario=sc,metodo=k,rif=rf,blocco=L,pb_log_giorno=mu,inf=lo,sup=hi,p_max=pv,repliche=num))
    return detail,ci,attr,conf
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        complete=list(pool.map(esegui,areas))
    for k,data in zip(['robustezza_F','bande_F','attribuzione_F','anticipo_F'],zip(*complete)):
        salva([row for a in data for row in a],k)
