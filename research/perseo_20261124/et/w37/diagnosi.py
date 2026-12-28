"""Diagnosi descrittiva posteriore alle previsioni, senza alcun ritorno sulle scelte."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
q=p/'privato'
d=pd.read_csv(q/'previsioni.csv.gz')
def save(k,v):v.to_csv(p/(k+'.csv'),index=False,float_format='%.11g')
rows=[];comp=[];quality=[]
for (m,g),x in d.groupby(['area','gruppo']):
    with np.load(q/f'prev_{g}_{m}.npz') as ar,np.load(q/f'effetti_{g}_{m}.npz') as yy:
        y=yy['y'][8,:,:,1];fees,orders,prot=yy['aux'][8].transpose(2,0,1)
        ix=ar['ix'];tgt=ar['prev'][8];th=ar['bar'][8]
        mask=np.isfinite(y)&np.isfinite(tgt[:,:,0,1])
        for k,lab in enumerate(['TEORIA','FISSA100','DIRETTA','MEDIA','ZERO']):
            forecast=tgt[:,:,k,1]
            for r,barrier in [('zero',0),('fissa',5),('dinamica',th[:,k,None])]:
                active=mask&(forecast>barrier)
                control=x[(x.stimatore==lab)&(x.soglia==r)].iloc[0]
                assert active.sum()==control.tagli and mask.sum()==control.casi
                assert (y[active]>1.e-8).sum()==control.favorevoli
                assert abs(np.square(forecast[mask]-y[mask]).mean()-control.mse)<1.e-7
                paired=active&np.flip(mask,axis=1)&~np.flip(active,axis=1)
                other=np.flip(y,axis=1)
                for tag,sel in [('proposte',active),('rifiuti',mask&~active)]:
                    a=y[sel];n=len(a);f=fees[sel];h=prot[sel]
                    rows.append([m,g,lab,r,tag,n,int((a>1.e-8).sum()),int((a< -1.e-8).sum()),int((h>1.e-8).sum()),int(((h>1.e-8)&(a< -1.e-8)).sum()),
                        a.sum(),f.sum(),(a+f).sum(),h.sum(),int(((a+f>1.e-8)&(a< -1.e-8)).sum()),orders[sel].sum()])
                comp.append([m,g,lab,r,paired.sum(),int((y[paired]-other[paired]>1.e-8).sum()),y[paired].sum(),other[paired].sum()])
        ixr=x[x.soglia=='dinamica'].set_index('stimatore')
        for k in ['TEORIA','FISSA100','DIRETTA','MEDIA']:
            for ref in ['ZERO','TEORIA']:
                if k==ref:continue
                quality.append([m,g,k,ref,int(ixr.loc[k].mse<ixr.loc[ref].mse),100*(1-ixr.loc[k].mse/ixr.loc[ref].mse)])
frame=pd.DataFrame(rows,columns='area gruppo stimatore soglia azione n vantaggi perdite minimi_migliori sacrifici N commissioni N_piu_costi P da_positivo_a_negativo ordini'.split())
matched=pd.DataFrame(comp,columns='area gruppo stimatore soglia n migliore N altro'.split())
for key,df in [('diagnosi',frame),('confronto_coppia',matched)]:
    group=list(df.columns[:df.columns.get_loc('n')])
    s=df[df.gruppo!='FULL'].groupby([k for k in group if k!='gruppo']).sum(numeric_only=True).reset_index()
    s['gruppo']='30'
    z=pd.concat([df[df.gruppo=='FULL'],s])
    for k in ['N','commissioni','N_piu_costi','P','altro']:
        if k in z:z[k+'_medio_pb']=z[k]/z.n.replace(0,np.nan)
    save(key,z)
acc=pd.DataFrame(quality,columns='area gruppo modello riferimento meglio riduzione_mse_pct'.split())
save('accuratezza',acc)
print('Errore, proposte e costi locali verificati',len(d))
