from base import *
from scipy.stats import spearmanr
tab={k:[] for k in ('eventi','fedelta','scomposizione','rischio','apprendimento','bande','panieri','estremi','copertura')}
def means(x):return np.mean(x) if len(x)>0 else np.nan
def q90(x):return np.quantile(x,.9) if len(x)>0 else np.nan
def bands(key,family,mat,blocks=(13,)):
    if not mat:return
    Y=np.column_stack(list(mat.values()))
    if len(Y)<5 or not np.isfinite(Y).all():return
    for b in blocks:
        l,r,p=simband(Y,block=b)
        for j,k in enumerate(mat):
            tab['bande'].append(dict(**key,famiglia=family,voce=k,n=len(Y),blocco=b,media=Y[:,j].mean(),inf=l[j],sup=r[j],p=p[j]))
def calc(m,g,H):
    with np.load(Q/f'{m}_{g}_{H}.npz') as ar:d=dict(ar)
    full=g=='FULL';h=d['h'];ok=d['mask'];test=d['test'];n=len(h)
    methods=['L','C','D','BL','BD','media','uscita','doppia','saldo']
    keys={k:(k if j<5 else 'D') for j,k in enumerate(methods)}
    gates={k:(np.ones(n,bool) if j<5 else d['gate_'+k]) for j,k in enumerate(methods)}
    allnet={k:{s:d[keys[k]+'_'+s+'_pnl']*gates[k] for s in scs} for k in methods}
    for pname in [k[2:] for k in d if k.startswith('p_')]:
        if not full and pname not in ['intero','2022-24','ordinari22','forti13']:continue
        v=d['p_'+pname]
        if not v.any():continue
        key=dict(area=m,titolare=H,periodo=pname)
        main=pname in ('intero','2022-24','ordinari22','forti13')
        if full:
            tab['copertura'].append(dict(**key,n=v.sum(),coperte=(v&ok).sum(),maturate=(v&test).sum(),mesi=len(np.unique(d['days'][v].astype('datetime64[M]'))),ripiego_D=(d['rip'][v]>0).sum()))
        prop=v&d['D_want'];common=prop.copy()
        for tag in ['L','C','D']:
            for sc in scs[:2]:common&=d[tag+'_'+sc+'_avail']
        errors={}
        for sc in scs[:2]:
            for tag in ['L','C','D']:
                err=d[tag+'_'+sc+'_err'][common]
                if full:
                    tab['fedelta'].append(dict(**key,scenario=sc,linea=tag,proposte=prop.sum(),comuni=common.sum(),
                       modifica=(d[tag+'_b'][common]!=d['L_b'][common]).sum(),mae=means(err),p90=q90(err),rms=np.sqrt(means(err**2))))
                if tag!='L':errors[tag+'_'+sc]=d['L_'+sc+'_err'][common]-err
        if full and main and H!='Zq':bands(key,'errore_evitatopb',errors)
        rp=d['risk'];rv=prop&np.isfinite(rp).all(1)
        if H!='Zq' and rv.any():
            a,b,c=rp[rv].T;loss=np.abs(c-a)-np.abs(c-b);hit=(b*c>0).astype(float)-(a*c>0)
            if full:
                tab['rischio'].append(dict(**key,n=len(c),mae_vol=means(abs(c-a)),mae_cov=means(abs(c-b)),
                    accuratezza_vol=means(a*c>0),accuratezza_cov=means(b*c>0),disaccordi=(a*b<0).sum(),cov_corretta=((a*b<0)&(b*c>0)).sum()))
                if main:bands(key,'rischio',dict(errore_evitato=loss,segno=hit))
        else:loss=hit=np.array([])
        for sc in scs:
            for tag in methods:
                base=keys[tag];x=base+'_'+sc+'_';on=gates[tag];r=v&on
                trade=d[x+'trade']&r;pn=allnet[tag][sc][v];cost=d[x+'cost'][r]
                rec=dict(**key,scenario=sc,metodo=tag,n=v.sum(),proposte=(d[base+'_want']&r).sum(),cambi=trade.sum(),
                   costo=cost.sum()/v.sum(),netto=pn.mean(),vince=(pn>0).sum(),perde=(pn<0).sum())
                if full:
                    tab['eventi'].append(dict(**rec,solo_cambi=means(pn[pn!=0]),senza_tre=means(np.sort(pn)[:-3]),
                        solo_capienza=d[x+'cap'][r].sum(),non_valutabili=d[x+'absent'][r].sum(),positivo=pn[pn>0].sum()/len(pn),negativo=pn[pn<0].sum()/len(pn)))
                    pieces=d[x+'pieces'][r].sum(0)/v.sum()
                    tab['scomposizione'].append(dict(**key,scenario=sc,metodo=tag,**dict(zip(['uscita_gruppo','dest_gruppo','uscita_etf','dest_etf','assenti','vincoli','quantita','commissioni'],pieces)),netto=pn.mean()))
                else:
                    tab['panieri'].append(dict(**rec,gruppo=g,delta_L=(pn-allnet['L'][sc][v]).mean(),delta_D=(pn-allnet['D'][sc][v]).mean(),
                       errore_evitato=means(errors.get(tag+'_c'+sc[1],[])),mae_rischio_evitato=means(loss),segno_extra=means(hit)))
        if not full:continue
        if main:
            block=(5,13,26) if pname=='intero' else (13,)
            bands(key,'mantenimento',{t+'_'+s:allnet[t][s][v] for t in methods for s in scs},block)
            bands(key,'differenze',{t+'-'+b+'_'+s:(allnet[t][s]-allnet[b][s])[v] for t,b in [('C','L'),('D','L'),('D','BD'),('saldo','D'),('uscita','D'),('doppia','D')] for s in scs},block)
            # Stesso periodo effettivamente stimabile.
            for tag in methods:
                for sc in scs:
                    x=allnet[tag][sc][v&test]
                    tab['estremi'].append(dict(**key,scenario=sc,metodo=tag,n=len(x),netto=means(x),eseguiti=(x!=0).sum(),
                          senza3=means(np.sort(x)[:-3]),peggio=min(x,default=np.nan),meglio=max(x,default=np.nan)))
        for j,tar in enumerate(['vendita','acquisto','c1','c2']):
            for lim,tipo in [(v&test,'tutte'),(prop&test,'proposte')]:
                mask=lim&np.isfinite(d['y'][:,j])
                y=d['y'][mask,j];pr=d['est'][mask,j];bench=d['base'][mask,j];sel=d['sel'][mask,j]
                if not len(y):continue
                l1=(y-bench)**2;l2=(y-pr)**2
                tab['apprendimento'].append(dict(**key,bersaglio=tar,su=tipo,n=len(y),rmse_ridge=np.sqrt(l2.mean()),
                    rmse_media=np.sqrt(l1.mean()),r2=1-l2.sum()/l1.sum() if l1.sum()>0 else np.nan,
                    rango=spearmanr(y,pr).statistic if np.std(y)*np.std(pr)>0 else np.nan,
                    media_si=means(y[pr>0]),media_no=means(y[pr<=0]),si=(pr>0).sum(),lambda01=(sel==0).sum(),
                    lambda1=(sel==1).sum(),lambda10=(sel==2).sum()))
if __name__=='__main__':
    for m in ['TR','USA','EU']:
        for g in groups:calc(m,g,'G1')
    for holder in ['Z','Zq']:calc('TR','FULL',holder)
    for k,v in tab.items():save(v,k)
    z=pd.DataFrame(tab['panieri'])
    def half(v):
        return dict(n=len(v),positivi=(v.netto>0).sum(),mediana=v.netto.median(),meglio_L=(v.delta_L>0).sum(),
            meglio_D=(v.delta_D>0).sum(),piu_fedele=(v.errore_evitato>0).sum(),mae_rischio=(v.mae_rischio_evitato>0).sum(),
            segno_rischio=(v.segno_extra>0).sum())
    K=['area','periodo','scenario','metodo']
    save([dict(**dict(zip(K,k)),**half(v)) for k,v in z.groupby(K)],'meta')
    print({k:len(v) for k,v in tab.items()})
