"""F17. Esiti a cinque sedute sui cambi di Z e decisioni effettive sui conti distinti."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S
from segnali import V,SC,NUOVE
assert __debug__
B,W,O=map(Path,sys.argv[1:])
def write(tag,ar):pd.DataFrame(ar).to_csv(O/f'{tag}.csv',index=False,float_format='%.10g')
def err(p,y):return np.sqrt(np.mean((p-y)**2))
prev=[];scelte=[];bracci=[];mat=[];costi=[]
for m in ['TR','USA','EU']:
    sel=pd.read_csv(W/f'{m}_decisioni.csv')
    st=pd.read_csv(W/f'{m}_esiti.csv').query("periodo=='lungo'")
    for (s,k),a in st.groupby(['scenario','regola']):
        for g,b in [('catalogo',a[a.gruppo=='FULL']),('meta',a[a.gruppo!='FULL'])]:
            bracci.append(dict(area=m,scenario=s,regola=k,gruppo=g,**b[['proposte','ammissibili','rinviate','dimezzate','protette','fasce','accorpate','incroci','ordini']].sum().to_dict()))
    with np.load(B/f'{m}_ordini.npz') as z,np.load(W/f'{m}_pesi.npz') as db,np.load(W/f'{m}_azioni.npz') as ac:
        for g in G:
            name=dict(area=m,gruppo=g)
            with np.load(W/f'{m}_{g}_fit.npz') as a:
                y=a['y'];p=a['pred'];f=a['cand'];u=np.isfinite(y[:,0])&np.isfinite(p[:,0])
                t=a['k'];safe=a['safe'];cost=a['c'];turn=a['turn'];legs=a['legs']
                # Commissioni da eseguiti del piano sull'asta del giorno, esclusi stop.
                o=z[f'lungo_{g}_c1_Z'];o=o[o['stop']==0]
                idx=np.searchsorted(t,o['day']);good=(idx<len(t))&(t[np.minimum(idx,len(t)-1)]==o['day'])
                n=np.bincount(idx[good],o['fee'][good],minlength=len(t))
                rawfee=cost*turn
                for grp,b in [('tutte',np.ones(len(t),bool)),('cambi',safe)]:
                    k=u&b
                    if k.any():
                        prev.append(dict(**name,tipo=grp,proposte=b.sum(),casi=k.sum(),utili=int(y[k,1].sum()),
                           lordo_pb=10000*y[k,0].mean(),costo_pb=10000*cost[k].mean(),netto_pb=10000*(y[k,0]-cost[k]).mean(),
                           rmse_zero=10000*err(y[k,0],0),rmse_media=10000*err(y[k,0],f[k,0,0]),rmse_modello=10000*err(y[k,0],p[k,0]),
                           brier_media=err(y[k,1],f[k,0,1])**2,brier_modello=err(y[k,1],p[k,1])**2))
                    costi.append(dict(**name,tipo=grp,n=b.sum(),stimato_piano=rawfee[b].sum(),eseguito_asta=n[b].sum(),
                            nessun_eseguito=(n[b]==0).sum(),ipotetico_minimo=(.0015*turn[b]).sum()+b[legs[:,0].astype(int)].sum()))
                k=u&safe
                for tag,wait in [('A',p[:,0]<=0),('B',p[:,0]<=cost),('D',(p[:,0]<=cost)&(p[:,1]<=.5))]:
                    a1=wait&k;net=y[:,0]-cost
                    scelte.append(dict(**name,regola=tag,disponibili=k.sum(),rinviati=a1.sum(),perdite_evitate=(a1&(net<=0)).sum(),
                            guadagni_persi=(a1&(net>0)).sum(),netto_rinviati_pb=net[a1].mean()*1e4 if a1.any() else np.nan,
                            netto_accettati_pb=net[k&~wait].mean()*1e4 if (k&~wait).any() else np.nan,
                            netto_rinviati_ponderato_pb=np.average(net[a1],weights=turn[a1])*1e4 if a1.any() else np.nan))
            scelta=sel[sel.gruppo==g]
            valid=((scelta.n>=12)&(scelta.forti>=2)).values
            for k in SC:
                a=scelta[k]
                mat.append(dict(**name,regola=k,liberi=valid.sum(),diverso_Z=(a!='Z').sum(),finestra23=((a!='Z')&scelta.t.between(24,46)).sum(),
                             diverso_N=(a!=scelta.N).sum(),diverso_C=(a!=scelta.C).sum(),diverso_P=(a!=scelta.P).sum(),
                             **{'scelte_'+j:(a==j).sum() for j in V}))
            for name in NUOVE:
                key=f'lungo_{g}_c1_{name}';a=ac[key];b=st[st.chiave==key].iloc[0]
                assert np.sum(a[:,3]==0)==b.rinviate and np.sum(a[:,3]==1)==b.dimezzate
                assert (a[:,0]+1==a[:,1]).all() and ((a[:,9]<0)|(a[:,9]>a[:,1])).all()
write('previsioni',prev);write('cambi_Z',scelte);write('esecuzione',bracci);write('selezione',mat);write('commissioni_teoriche',costi)
print(pd.DataFrame(prev).query("gruppo=='FULL'").round(5).to_string(index=False))
print(pd.DataFrame(scelte).query("gruppo=='FULL'").round(3).to_string(index=False))
