from market import *
def extra():
    out=[];details=[];sensitivity=[];candidates=pd.read_csv(P/'candidati.csv')
    for m in ['TR','USA','EU']:
        e,d,_,names,z,w,q,run=tc.markets(m)
        fx=tc.rates(m,d);mo,months=cal(d)
        c,div,turn,u=inputs(m,d,names)
        bm=int(e['bm']);ids=np.arange(len(names));listing=pd.to_datetime(u.listing,errors='coerce').to_numpy()
        with np.load(P/f'conto_{m}_c1_Z.npz') as f:y=f['v'];o=f['o']
        holdings=np.zeros_like(e['op'])
        np.add.at(holdings,(o['day'],o['id']),o['qty'])
        holdings=holdings.cumsum(0);assert np.all(holdings>=0)
        capital=holdings*e['op']/fx[:,None]
        for h,(i,b,month) in enumerate(zip(mo,mo[1:],months)):
            t=i-1;zr=100*(y[b]/y[i]-1)
            p=c[t-63:i];r=(p[1:]+div[t-62:i])/p[:-1]-1
            adv=turn[i-21:i].mean(0)
            target=np.floor(0.95*5000*fx[i]/e['pc'][i])
            eligible=(np.isfinite(r).sum(0)>=60)&np.isfinite(c[t])&(np.isnat(listing)|(listing<=d[t].to_datetime64()))&(target>=1)&(np.floor(e['med'][i]*.10)>=target)
            a=ids[eligible]
            g=u.gruppo17.to_numpy()[a]
            order=np.lexsort((a,-adv[a],g));j=a[order[np.r_[True,np.diff(g[order])!=0]]]
            liq=candidates.query("area==@m and mese==@month").id.to_numpy(int)
            net,qty,_=probe(e,fx,i,b,ids)
            exposure=capital[i:b].sum(0)
            for tag,x in [('cap',a),('gruppi',j),('liquidi',liq)]:
                ok=np.isfinite(net[x])&(qty[x]>0)
                win=pair(x,net,qty)
                out.append(dict(area=m,mese=month,universo=tag,Z=zr,picco=zr>=10,n=len(x),comprati=(qty[x]>0).sum(),mancanti=np.isnan(net[x]).sum(),
                    due=(ok&(net[x]>2)).sum(),positivi=(ok&(net[x]>0)).sum(),oltre2_pct=100*(ok&(net[x]>2)).mean(),
                    mediana=np.nanmedian(net[x]),coppia=mean2(win,net),copertura_inizio=100*capital[i,x].sum()/capital[i].sum() if capital[i].sum()>0 else np.nan,
                    copertura=100*exposure[x].sum()/exposure.sum() if exposure.sum() else np.nan,investito=exposure.sum(),incluso=exposure[x].sum()))
                for rank,k in enumerate(win):
                    details.append(dict(area=m,mese=month,tipo=tag,rango=rank+1,simbolo=u.iloc[k].symbol,indice=u.iloc[k].indice,netto=net[k],adv=adv[k]))
            for k in ids[exposure>0]:
                details.append(dict(area=m,mese=month,tipo='Z',simbolo=u.iloc[k].symbol,indice=u.iloc[k].indice,adv=adv[k],
                       in_cap=k in a,in_gruppo=k in j,in_liquidi=k in liq,quota=100*exposure[k]/exposure.sum()))
    save(details,'universi_nomi',P);x=pd.DataFrame(out)
    save(x,'universi_dettaglio',P);save(x.drop(columns=['investito','incluso']),'universi')
    for (m,tag),g in x.groupby(['area','universo']):
        for per,date in [('2022-23','2024'),('2022-24','2025')]:
            for typ,test in [('tutti',g.mese<date),('ordinari',(g.mese<date)&~g.picco),('negativi',(g.mese<date)&(g.Z<0))]:
                v=g[test];u=v[v.n>=2]
                sensitivity.append(dict(area=m,universo=tag,periodo=per,tipo=typ,mesi=len(v),validi=len(u),n=v.n.mean(),somma=v.n.sum(),entrati=v.comprati.sum(),mancanti=v.mancanti.sum(),
                  copertura=100*v.incluso.sum()/v.investito.sum(),quota_oltre2=v.oltre2_pct.mean(),diffusi=(u.oltre2_pct>=25).sum(),
                  coppia_med=u.coppia.median(),con_due=(u.due>=2).sum(),coppia_batte=(u.coppia>u.Z).sum(),mediana_batte=(v.mediana>v.Z).sum()))
    save(sensitivity,'universi_sintesi')
def cash():
    m='TR';e,d,_,names,z,w,q,run=tc.markets(m);mo,months=cal(d)
    frozen=q['Z'].copy();pre=np.load(P/'scelte_TR.npz');check=[];ms=[]
    (P/'cash').mkdir(exist_ok=True)
    pk=pd.read_csv(O/'mesi.csv').query("area=='TR'").picco.to_numpy(bool)
    for sc in tc.S:
        base=np.load(P/f'conto_TR_{sc}_Z.npz')['v']
        zr=(base[mo[1:]]/base[mo[:-1]]-1)*100
        for h,mm in enumerate(months):
            for k in ['Cassa']+(['F','T','L'] if mm in ['2022-02','2022-06','2023-04'] else []):
                a=z.copy();sl=slice(mo[h]-1,mo[h+1]-1)
                q['Z'][:]=frozen
                if k=='Cassa':q['Z'][sl]=0.
                else:a[sl]=np.where(w[sl]>0,pre[k][h],z[sl])
                y,o,logs,_=run(a,sc,'Z',0,10000.)
                np.testing.assert_array_equal(y[:mo[h]+1],base[:mo[h]+1])
                err,mc,_=tc.audit(e,o,0,y,sc,10000.)
                r=(y[mo[1:]]/y[mo[:-1]]-1)*100
                if sc=='c1' and k!='Cassa':np.testing.assert_array_equal(y[mo[0]:mo[-1]+1],np.load(P/'isolati'/f'{m}_{h}_{k}.npz')['v'])
                np.savez_compressed(P/'cash'/f'{sc}_{h}_{k}.npz',v=y,o=o)
                check.append(dict(mese=mm,sc=sc,scelta=k,mese_Z=zr[h],mese_alt=r[h],delta_mese=r[h]-zr[h],
                  tot23=compound(r[:24]),ord23=compound(r[:24][~pk[:24]]),picchi23=compound(r[:24][pk[:24]]),
                  tot=compound(r),ordinari=compound(r[~pk]),picchi=compound(r[pk]),delta_tot=compound(r)-compound(zr),
                  dd=dd(y[mo[0]:mo[-1]+1]),peggiora_picchi=((r<zr-1e-8)&pk).sum(),maxerr=err,cassa_min=mc))
                for i,u in enumerate(months):ms.append(dict(mese=mm,sc=sc,scelta=k,osservazione=u,Z=zr[i],r=r[i]))
    save(check,'difesa');save(ms,'esiti_difesa',P)
if __name__=='__main__':extra();cash()
