"""Diagnosi descrittiva sulle opportunità comuni con feedback disponibile. Nessun nuovo fit."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G
out=Path('f20/risultati');detail=[];summary=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        days=e['days'];mo=e['mo']
    with np.load(f'sim3/{m}_nav.npz') as H:
        for g in G:
            h=H[f'lungo_{g}_c1_H'][mo];strong=h[1:]/h[:-1]>=1.1
            for sc in ('c1','c2'):
                with np.load(f'sim20/{m}_{g}_{sc}_fit.npz') as f:
                    q=dict(f)
                z=q['z'];k=z[:,1].astype(int);t=np.searchsorted(mo,k,'right')-1;mt=np.searchsorted(mo,z[:,0],'right')-1
                y=q['y'][:,1:4];act=q['step'];idx=np.arange(len(t));chosen=q['choice'][mt]
                ok=(q['count'][mt,1]>=8)&np.isfinite(y).all(1)
                for rule,col in [('E',1),('L',2),('V',3)]:
                    model=chosen if rule!='E' else np.zeros(len(idx),int)
                    pred=q['pred'][idx,model]
                    wait=act[:,col];used=wait>0
                    opt=np.argmax(pred[:,3:],axis=1)
                    proposal=np.where(used,np.searchsorted([1,3,5],wait),opt)
                    active=ok&used
                    net=pred[idx,proposal];utility=pred[idx,proposal+3]
                    adj=net+q['bias'][mt,model,proposal];target=y[idx,proposal]
                    floor=np.maximum(q['mean'][mt,proposal],0.)
                    gap=adj-floor-.25*q['rmse'][mt,model,proposal]
                    assert ((gap[active]>1.e-12)&(net[active]>floor[active]+1.e-12)&(utility[active]>0)).all()
                    if rule=='V' and g=='FULL':
                        for j in np.flatnonzero(active):
                            detail.append(dict(area=m,scenario=sc,mese=str(days[k[j]])[:7],periodo='forte' if strong[t[j]] else 'ordinario',durata=wait[j],
                                fonte=['F19','252','63'][model[j]],stimato=net[j]*10000,corretto=adj[j]*10000,superamento=gap[j]*10000,
                                reale=target[j]*10000,errore=(target[j]-adj[j])*10000))
                    for tag,mask in [('totale',ok),('ord22',ok&~strong[t]&(t>=24)&(t<47)),('dal24',ok&(t>=48)),('senza26',ok&(t<72)),('forti',ok&strong[t])]:
                        sel=mask&used;skipped=mask&~used&(utility>0)
                        stat=lambda x,ids=sel:10000*x[ids].mean() if ids.any() else np.nan
                        summary.append(dict(area=m,gruppo=g,scenario=sc,regola=rule,periodo=tag,n=mask.sum(),attese=sel.sum(),
                                  previsione=stat(net),corretta=stat(adj),superamento=stat(gap),reale=stat(target),sovrastima=stat(adj-target),
                                  guadagni=(sel&(target>1.e-12)).sum(),perdite=(sel&(target< -1.e-12)).sum(),
                                  escluse=skipped.sum(),valore_escluse=stat(target,skipped),attese_troppo_lunghe=(sel&(wait>1)&(target<y[:,0]-1.e-12)).sum(),
                                  peggiore=10000*target[sel].min() if sel.any() else np.nan,
                                  migliore=10000*target[sel].max() if sel.any() else np.nan))
    print(m,flush=True)
d=pd.DataFrame(summary)
d.query("gruppo=='FULL'").to_csv(out/'calibrazione.csv',index=False,float_format='%.10g')
pd.DataFrame(detail).to_csv(Path('sim20')/'rinvii_comuni.csv',index=False,float_format='%.10g')
a=d.query("gruppo!='FULL'").copy()
for c in ['reale','corretta','superamento','sovrastima','previsione']:
    a[c+'_somma']=a[c].fillna(0)*a.attese
b=a.groupby(['area','scenario','regola','periodo'],as_index=False).agg({k:'sum' for k in ['n','attese','guadagni','perdite','escluse','attese_troppo_lunghe']+[c for c in a if c.endswith('_somma')]})
for c in ['reale','corretta','superamento','sovrastima','previsione']:
    b[c]=b.pop(c+'_somma')/b.attese
b.to_csv(out/'calibrazione_panieri.csv',index=False,float_format='%.10g')
