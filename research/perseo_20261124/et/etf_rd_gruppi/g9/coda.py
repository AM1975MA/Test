"""Diagnosi post G9C. Nuova classificazione dei danni gravi senza cambiare D."""
from conti9 import *
def main():
    configure();fac=factories();rows=[];counts=[];mat={};drops=[];years=[];halves=[];t0=time.time()
    for m in AREAS:
        e=area(m);mo=e['mo'];paths={};ref=load(P9/f'{m}_conto.npz')
        for g in G:
            full=g=='FULL';fast,py,check=cover(e,g,fac)
            a=load(R/f'{m}_{g}_eventi.npz');x=load(P9/f'{m}_{g}_costi.npz');st=load(P9/f'{m}_{g}_stime.npz')
            h=a['h'];month=np.searchsorted(mo,h,side='right')-1
            old=x['mat'];u=old.copy();bad=u[:,:,0]<=1.e4*np.log(.97)
            u[:,:,3][bad]+=u[:,:,2][bad];u[:,:,2][bad]=0.
            np.testing.assert_allclose(u[:,:,0],u[:,:,1]-u[:,:,2]-u[:,:,3],rtol=0,atol=1.e-9)
            alt=fit9(x['x'],h,u);est=alt['pre'];T=est[:,0]>est[:,1]+2*est[:,4]
            flags={'Z':st['Z']>0,'G9':st['G9']>0,'T':T,'V':(st['G9']>0)&T}
            np.savez_compressed(P9/f'{m}_{g}_coda.npz',pre=est,T=T,V=flags['V'])
            if full:
                for k in mo[[36,48,72]]:
                    ix=h<k;y=u[ix].copy();y[h[ix]+23>=k]=np.nan
                    np.testing.assert_array_equal(fit9(x['x'][ix],h[ix],y)['pre'],est[ix])
                for i,sc in enumerate(CAL):
                    for period in ['intero','triennio','forti','altri69','ord22']:
                        sel=x['ok']&MASK[period][month]&np.isfinite(st['G9'])
                        ext=u[:,i,3]>1.e-7;orig=old[:,i,3]>1.e-7
                        for tag in ['G9','T','V']:
                            d=flags[tag];taken=sel&d
                            counts.append(dict(area=m,scenario=sc,periodo=period,modello=tag,n=sel.sum(),attese=taken.sum(),E_disponibili=(sel&orig).sum(),
                              extra_disponibili=(sel&ext&~orig).sum(),E_persi=(taken&orig).sum(),extra_persi=(taken&ext&~orig).sum(),
                              delta_G9=(sel&(flags['G9']!=d)).sum(),netto_pb=(np.mean(u[sel,i,0]*d[sel]) if sel.any() else np.nan)))
            for sc in SC:
                metrics={};r={}
                for tag,flag in flags.items():
                    ss=swapplan(a,flag);y,o,c=fast(sc,ss);r[tag]=monthly(y,mo);v=metric(y,mo);metrics[tag]=v
                    j=o['id'].astype(int);k=o['day'].astype(int);lag,frac,bp,_=S[sc];assert e['ok'][k,j].all()
                    _,idx=np.unique(k*e['op'].shape[1]+j,return_inverse=True)
                    assert (np.bincount(idx,weights=abs(o['qty']))[idx]<=np.floor(frac*np.minimum(e['vol'][k,j],e['med'][k,j]))).all()
                    np.testing.assert_allclose(o['fee'],1+abs(o['price']*o['qty'])*bp/10000,atol=1.e-9,rtol=0.)
                    if full:
                        if tag in ['Z','G9']:verify(y,o,ref[sc+tag],ref[sc+tag+'o'])
                        else:
                            py(sc,ss,y,o)
                            if sc[0]!='v':check(sc,ss,y,o,c)
                            paths[sc+tag]=y;paths[sc+tag+'o']=o
                        assert inventory(e,y,o)['cash'].min()>=-1.e-6
                    rows.append(dict(area=m,gruppo=g,scenario=sc,modello=tag,attese=flag.sum(),cambi_da_G9=(flag!=flags['G9']).sum(),**v))
                if not full:continue
                for origin in ['Z','G9']:
                    for tag in ['T','V']:mat[m,sc,origin+'_'+tag]=1.e4*(r[tag]-r[origin])
                for tag in ['Z','RQ','G9','F','T','V']:
                    y=(ref if tag not in ['T','V'] else paths)[sc+tag];_,age=times(y)
                    for yr in [2022,2023,2024]:
                        lo=mo[(yr-2020)*12];hi=mo[(yr-2019)*12];sel=age[lo+1:hi+1]
                        years.append(dict(area=m,scenario=sc,modello=tag,anno=yr,stallo=(sel>=63).sum(),massimo_sedute_sotto_picco=sel.max(),rendimento=100*(y[hi]/y[lo]-1)))
                    if m!='TR' or sc not in CAL or tag not in ['G9','F','T']:continue
                    f=flags[tag] if tag!='F' else st['F']>0
                    mainv=metric(y,mo)
                    for i in np.flatnonzero(f):
                        without=f.copy();without[i]=False
                        w,_,_=fast(sc,swapplan(a,without))
                        assert np.array_equal(y[:h[i]+lag+1],w[:h[i]+lag+1])
                        b=metric(w,mo)
                        drops.append(dict(scenario=sc,modello=tag,evento=i+1,data=e['days'][h[i]],**b,delta_stallo=b['stallo']-mainv['stallo'],delta22=b['ord22']-mainv['ord22'],delta13=b['forti']-mainv['forti']))
            if full:np.savez_compressed(P9/f'{m}_percorsi_coda.npz',**paths)
        print(m,round(time.time()-t0,1),flush=True)
    t=tab(rows,'coda_tutti',True);assert len(t)==93*6*4
    tab(t[t.gruppo=='FULL'],'coda')
    z=tab(counts,'coda_errori_tutti',True);tab(z[(z.area=='TR')|(z.periodo=='intero')],'coda_errori')
    tab(years,'stallo');d=tab(drops,'omissioni_TR',True);summary=[]
    for (sc,tag),group in d.groupby(['scenario','modello']):
        summary.append(dict(scenario=sc,modello=tag,n=len(group),min22=group.ord22.min(),max22=group.ord22.max(),min13=group.forti.min(),max13=group.forti.max(),massimo_danno13_evitato=group.delta13.max(),min_stallo=group.stallo.min(),max_stallo=group.stallo.max(),min_saldo=group.finale.min(),max_saldo=group.finale.max()))
    tab(summary,'omissioni')
    for (m,sc),q in t[t.gruppo!='FULL'].groupby(['area','scenario']):
        z=q[q.modello=='Z'].set_index('gruppo');assert len(z)==30
        for tag in ['T','V']:
            a=q[q.modello==tag].set_index('gruppo')
            ok=(a.finale>z.finale)&(a.forti>=z.forti)&(a.ord22>z.ord22)&(a.stallo<z.stallo)
            halves.append(dict(area=m,scenario=sc,modello=tag,saldo_med_pct=100*(a.finale/z.finale-1).median(),positivi=(a.finale>z.finale).sum(),pos22=(a.ord22>z.ord22).sum(),pos13=(a.forti>=z.forti).sum(),meno_stallo=(a.stallo<z.stallo).sum(),tutti=ok.sum(),coppie=ok.groupby(ok.index.str[:2]).all().sum()))
    tab(halves,'coda_meta')
    vals=[]
    for block in (3,6,12):
        stats=bands(np.stack(list(mat.values()),axis=1),block)
        for i,(m,sc,pair) in enumerate(mat):
            vals.append(dict(area=m,scenario=sc,confronto=pair,blocco=block,media_pb=stats[0][i],inf=stats[1][i],sup=stats[2][i],p=stats[3][i]))
    b=tab(vals,'coda_bande_tutte',True);tab(b[b.blocco==6],'coda_bande')
if __name__=='__main__':main()
