"""Confronti a parità di stato e frequenza, con utilità espressa in punti base netti."""
import sys
import numpy as np,pandas as pd
from pathlib import Path
from criteri import G,S
assert __debug__
out=Path('f20/risultati');rows=[];learn=[];acts=[];seq=[]
def save(z,k):
    pd.DataFrame(z).to_csv(out/(k+'.csv'),index=False,float_format='%.10g')
def avg(x):return np.mean(x) if len(x) else np.nan
def bucket(t):
    return {'totale':t>=0,'ord22':(t>=24)&(t<47)&~strong[t],'ord44':(t<47)&~strong[t],
            'forti':strong[t],'dal24':t>=48,'fino23':t<48,'senza26':t<72}
def spread(elig,k):
    ret=np.zeros(len(k),bool)
    nextday=0
    for i in np.flatnonzero(elig):
        if k[i]>=nextday:ret[i]=True;nextday=k[i]+10
    assert (np.diff(k[ret])>=10).all()
    return ret
def confronta(origine,regola,z,wait,mat,fees,ok,t,k,sc,eligible):
    # La prima colonna di mat e' il piano immediato. Le colonne 1:4 sono ritardi con identica gestione restante.
    idx=np.searchsorted([0,1,3,5],wait)
    assert np.array_equal(np.array([0,1,3,5])[idx],wait)
    assert np.isfinite(mat[ok]).all()
    assert (wait[ok&~eligible]==0).all()
    core=mat[:,:4];masked=spread(ok,k)
    for period,mask in bucket(t).items():
        for clean in (0,1):
            sel=np.flatnonzero(mask&(masked if clean else ok))
            n=len(sel)
            if not n:continue
            R=core[sel];a=idx[sel];yr=np.where(eligible[sel],t[sel]//12,-1)
            gain=R[np.arange(n),a]-R[:,0]
            direct=fees[sel,0]-fees[sel,a]
            expected=np.zeros(n);random=None
            if g=='FULL' and origine=='conto' and period in ('totale','ord22','dal24'):
                random=np.zeros(10000)
                rng=np.random.default_rng(20261230)
            for v in np.unique(yr):
                j=np.where(yr==v)[0]
                weights=np.bincount(a[j],minlength=4)/len(j)
                expected[j]=(R[j]-R[j,:1])@weights
                if random is not None:
                    perms=a[j][rng.random((len(random),len(j))).argsort(axis=1)]
                    random+=(R[j[None,:],perms]-R[j,0]).sum(1)/n
            med=gain.mean()
            rec=dict(area=m,gruppo=g,scenario=sc,origine=origine,regola=regola,periodo=period,distanti=clean,eventi=n,mobilitabili=eligible[sel].sum(),
                subito=(a==0).sum(),giorno1=(a==1).sum(),giorno3=(a==2).sum(),giorno5=(a==3).sum(),rinvii=(a>0).sum(),
                meglio=(gain>1.e-7).sum(),peggio=(gain< -1.e-7).sum(),media=med,per_rinvio=avg(gain[a>0]),
                senza_migliore=avg(np.delete(gain,gain.argmax())),casuale=expected.mean(),scelta=med-expected.mean(),
                commissioni=direct.mean(),vs_immediato_Z=(mat[sel,a]-mat[sel,-1]).mean() if origine=='conto' else med,
                cambi_utili=((a==0)&(R[:,1:].max(1)>R[:,0]+1e-7)).sum(),
                max_inutile=((a==0)&(R[:,1:].max(1)<=R[:,0]+1e-7)).sum())
            if random is not None:
                rec.update(q025=np.quantile(random,.025),q975=np.quantile(random,.975),
                    p_perm=(1+(random>=med-1.e-9).sum())/10001)
            rows.append(rec)
def apprendimento(fo,sc):
    z,y,p,step,choice,bias,rmse,count=(fo[x] for x in ('z','y','pred','step','choice','bias','rmse','count'))
    k=z[:,1].astype(int);t=np.searchsorted(mo,k,'right')-1;mt=np.searchsorted(mo,z[:,0],'right')-1
    ok=np.isfinite(y[:,0])&np.isfinite(p[:,0,0]);act=ok&(count[mt,1]>=8)
    for tag,mask in bucket(t).items():
        j=np.where(act&mask)[0]
        if len(j):
            ii=choice[mt[j]];sel=p[j,ii,:3];hist=fo['mean'][mt[j]]
            ynet=y[j,1:4]
            def score(v):return np.mean((v-ynet)**2)**.5*10000
            learn.append(dict(area=m,gruppo=g,scenario=sc,periodo=tag,n=len(j),storica=score(hist),
                f19=score(p[j,0,:3]),lenta=score(p[j,1,:3]),veloce=score(p[j,2,:3]),scelta=score(sel),
                corretta=score(sel+bias[mt[j],ii]),media_errore=10000*np.mean(sel-ynet),margine=2500*rmse[mt[j],ii].mean(),
                modello19=(ii==0).sum(),emivita252=(ii==1).sum(),emivita63=(ii==2).sum(),
                uscite_forti=step[j,5].sum(),entrate_forti=step[j,6].sum(),variati_V=(step[j,2]!=step[j,3]).sum()))
    if g=='FULL':
        for q in range(82):
            seq.append(dict(area=m,scenario=sc,mese=str(days[mo[q]])[:7],maturi=count[q,0],validati=count[q,1],
                            esperto=['F19','252','63'][choice[q]] if count[q,1]>=8 else 'avvio',
                            margine_pb=2500*rmse[q,choice[q]].mean() if count[q,1]>=8 else np.nan))
    with np.load(f'sim19/{m}_{g}_{sc}_fit.npz') as prev:cost=prev['fees']
    # Le spese sono gia' differenze immediate meno attesa in F19.
    mat=10000*np.column_stack((np.zeros(len(z)),y[:,1:4]))
    fees=-10000*np.column_stack((np.zeros(len(z)),cost))
    for rule,col in zip('aBELV',[8,0,1,2,3]):confronta('comune',rule,z,step[:,col],mat,fees,ok,t,k,sc,ok if rule in 'aB' else act)

for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        days=e['days'];mo=e['mo']
    with np.load(f'sim3/{m}_nav.npz') as H,np.load(f'sim20/{m}_azioni.npz') as az,np.load(f'sim20/{m}_attese.npz') as at,np.load(f'sim20/{m}_rami.npz') as branches:
        for g in G:
            h=H[f'lungo_{g}_c1_H'][mo];strong=h[1:]/h[:-1]>=1.1
            for sc in S:
                if sc[0]=='c':
                    with np.load(f'sim20/{m}_{g}_{sc}_fit.npz') as d:apprendimento(dict(d),sc)
                kk=f'lungo_{g}_{sc}_P';z=az[kk];k=z[:,1].astype(int);wait=z[:,9].astype(int)
                t=np.searchsorted(mo,k,'right')-1
                paths=branches[kk]
                assert paths.shape==(len(z),5,3)
                ok=k+10<=mo[-1]
                assert np.isnan(paths[~ok]).all() and np.isfinite(paths[ok]).all()
                mat=(paths[:,:,0]-paths[:,:1,0])*10000/z[:,4:5]
                fees=paths[:,:,1]*10000/z[:,4:5]
                with np.load(f'sim20/{m}_{g}_c{sc[-1]}_fit.npz') as mod:
                    mt=np.searchsorted(mo,z[:,0],'right')-1
                    eligible=mod['count'][mt,1]>=8
                confronta('conto','P',z,wait,mat,fees,ok,t,k,sc,eligible)
                if g!='FULL':continue
                for rule in 'BELVP':
                    kk=f'lungo_{g}_{sc}_{rule}'
                    z=az[kk];k=z[:,1].astype(int);wait=z[:,9].astype(int)
                    t=np.searchsorted(mo,k,'right')-1
                    end=np.minimum(np.r_[k[1:],mo[-1]],k+wait)
                    days_held=at[kk];dur=np.searchsorted(days_held,end)-np.searchsorted(days_held,k)
                    assert dur.sum()==len(days_held) and (dur<=wait).all()
                    for tag,mask in bucket(t).items():
                        j=np.flatnonzero(mask)
                        acts.append(dict(area=m,scenario=sc,regola=rule,periodo=tag,eventi=len(j),incompleti=(k[j]+10>mo[-1]).sum(),
                            rinvii=(wait[j]>0).sum(),attese_1=(wait[j]==1).sum(),attese_3=(wait[j]==3).sum(),attese_5=(wait[j]==5).sum(),
                            sedute=dur[j].sum(),interrotte=(dur[j]<wait[j]).sum(),media=avg(dur[j][wait[j]>0])))
    print(m,flush=True)
d=pd.DataFrame(rows);x=pd.DataFrame(learn)
save(d[d.gruppo=='FULL'],'decisioni');save(x[x.gruppo=='FULL'],'apprendimento');save(acts,'attese');save(seq,'sequenza')
part=d[d.gruppo!='FULL'].copy()
part['scelta_positiva']=part.scelta>1e-7;part['media_positiva']=part.media>1e-7
part['combinati']=part.scelta_positiva&part.media_positiva
part.to_csv('sim20/decisioni_panieri.csv',index=False,float_format='%.10g')
outcols={'gruppo':'size','eventi':'median','rinvii':'median','media':'median','casuale':'median','scelta':'median','vs_immediato_Z':'median','scelta_positiva':'sum','media_positiva':'sum','combinati':'sum'}
save(part.groupby(['area','scenario','origine','regola','periodo','distanti'],as_index=False).agg(outcols),'decisioni_panieri')
z=x[x.gruppo!='FULL'].copy();z['batte_media']=z.scelta<z.storica-1.e-8;z['batte_f19']=z.scelta<z.f19-1.e-8;z['correzione_utile']=z.corretta<z.scelta-1.e-8
save(z.groupby(['area','scenario','periodo'],as_index=False).agg({**{k:'median' for k in ('n','storica','f19','lenta','veloce','scelta','corretta')},**{k:'sum' for k in ('batte_media','batte_f19','correzione_utile','variati_V')}}),'errori_panieri')
