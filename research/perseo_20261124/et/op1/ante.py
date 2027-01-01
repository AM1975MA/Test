from market import *
def main():
    out=[];full=[];mon=[];annual=[];names_out=[];record=[]
    for m in ['TR','USA','EU']:
        e,d,_,names,z,w,q,run=tc.markets(m)
        fx=tc.rates(m,d);mo,months=cal(d)
        c,div,turn,u=inputs(m,d,names);orig=q['Z'].copy()
        ids=np.arange(len(names));listing=pd.to_datetime(u.listing,errors='coerce').to_numpy()
        with np.load(P/f'conto_{m}_c1_Z.npz') as f:y=f['v']
        zr=100*(y[mo[1:]]/y[mo[:-1]]-1);pk=zr>=10
        plans=[]
        for h,(i,b,month) in enumerate(zip(mo,mo[1:],months)):
            t=i-1
            def signal(c,div,turn):
                p=c[t-63:i];r=(p[1:]+div[t-62:i])/p[:-1]-1
                adv=turn[i-21:i].mean(0)
                target=np.floor(0.95*5000*fx[t]/e['pc'][i])
                valid=(np.isfinite(r).sum(0)>=60)&np.isfinite(c[t])&(np.isnat(listing)|(listing<=d[t].to_datetime64()))&(target>=1)&(np.floor(e['med'][i]*.10)>=target)
                a=ids[valid];g=u.gruppo17.to_numpy()[a]
                order=np.lexsort((a,-adv[a],g));j=a[order[np.r_[True,np.diff(g[order])!=0]]]
                perf=lambda n:(c[t,j]+div[t-n+1:t+1,j].sum(0))/c[t-n,j]-1
                x=perf(21);ok=np.isfinite(x);breadth=np.mean(x[ok]>.02)
                val=perf(63);ranks=j[np.lexsort((j,-val))[:np.isfinite(val).sum()]]
                return len(j),ok.sum(),breadth,(ok.sum()>=10 and breadth<.25),ranks,j
            n,N,breadth,weak,rank,j=signal(c,div,turn)
            nr=signal(c[:i],div[:i],turn[:i])
            assert (n,N,breadth,weak)==nr[:4];np.testing.assert_array_equal(rank,nr[-2])
            net,qty,_=probe(e,fx,i,b,ids)
            p=pair(rank[:10],net,qty)
            plans.append((weak,rank[:2],p))
            out.append(dict(area=m,mese=month,chiusura=d[t].date(),candidati=n,validi=N,ampiezza=100*breadth,difesa=weak,Z=zr[h],picco=pk[h],rosa=len(rank[:10]),retro=mean2(p,net)))
            if h%12==0:
                for stop in ([12,24,36] if not h else [h+12]):
                    period=month[:4] if stop==h+12 else month[:4]+'-'+months[stop-1][2:4]
                    r,qty,_=probe(e,fx,i,mo[stop],ids)
                    best=pair(j,r,qty)
                    valid=(qty[j]>0)&np.isfinite(r[j])
                    vals=r[j][valid];ref=compound(zr[h:stop])
                    annual.append(dict(area=m,periodo=period,n=n,eseguiti=(qty[j]>0).sum(),mancanti=np.isnan(r[j]).sum(),misurati=valid.sum(),positivi=(vals>0).sum(),
                        mediana=np.median(vals),q75=np.percentile(vals,75),q90=np.percentile(vals,90),migliori_due=mean2(best,r),Z=ref,superano_Z=(vals>ref).sum()))
                    names_out.append(dict(area=m,periodo=period,uno=u.iloc[best[0]].symbol,due=u.iloc[best[1]].symbol,
                       tema1=u.iloc[best[0]].indice,tema2=u.iloc[best[1]].indice,r1=r[best[0]],r2=r[best[1]]))
        for sc in tc.S:
            base=np.load(P/f'conto_{m}_{sc}_Z.npz')['v']
            zb=100*(base[mo[1:]]/base[mo[:-1]]-1)
            for k in ['C','B','T','T2','D','R2']:
                a=z.copy();q['Z'][:]=orig;on=np.zeros(36,bool)
                for h,(weak,best,retro) in enumerate(plans):
                    if k=='D':weak=(h>0 and plans[h-1][0])
                    if k!='R2' and not weak:continue
                    sl=slice(mo[h]-1,mo[h+1]-1)
                    if k in ['C','D','B']:q['Z'][sl]*=(.5 if k=='B' else 0.)
                    else:
                        v=retro if k=='R2' else best
                        if len(v)<2:continue
                        if k.endswith('2'):a[sl,1]=np.where(w[sl,1]>0,np.where(v[0]==z[sl,0],v[1],v[0]),z[sl,1])
                        else:a[sl]=np.where(w[sl]>0,v,z[sl])
                    on[h]=True
                cap=round(10000*fx[0],2);v,o,_,_=run(a,sc,'Z',0,cap)
                err,mc,_=tc.audit(e,o,0,v,sc,cap)
                v=v/fx;np.testing.assert_array_equal(v[:mo[0]+1],base[:mo[0]+1])
                np.savez_compressed(P/f'amp_{m}_{sc}_{k}.npz',v=v,o=o,ids=a,quote=q['Z'])
                r=100*(v[mo[1:]]/v[mo[:-1]]-1)
                for h,mm in enumerate(months):mon.append(dict(area=m,sc=sc,metodo=k,mese=mm,attivo=on[h],Z=zb[h],r=r[h],picco=pk[h]))
                for l,f,tag in [(0,24,'2022-23'),(0,36,'2022-24'),(0,12,'2022'),(12,24,'2023'),(24,36,'2024')]:
                    sel=(np.arange(36)>=l)&(np.arange(36)<f)
                    full.append(dict(area=m,sc=sc,metodo=k,periodo=tag,Z=compound(zb[sel]),tot=compound(r[sel]),ordinari=compound(r[sel&~pk]),
                        picchi=compound(r[sel&pk]) if any(sel&pk) else np.nan,dd=dd(v[mo[l]:mo[f]+1]),n=sel.sum(),attivi=(on&sel).sum(),negativi=((zr<0)&sel).sum(),
                        perdite_coperte=((zr<0)&sel&on).sum(),picchi_coinvolti=(pk&on&sel).sum(),picchi_peggiori=((r<zb-1e-8)&pk&sel).sum(),errore=err,cassa_min=mc))
    save(out,'segnale');save(full,'prima');save(mon,'prima_mesi');save(annual,'fissi_estesi');save(names_out,'fissi_estesi_nomi',P)
if __name__=='__main__':main()
