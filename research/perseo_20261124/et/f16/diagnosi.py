"""Esiti delle previsioni con valutazione separata dai conti."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S
from segnali import V,SC,obiettivo
Z,W,O=map(Path,sys.argv[1:]); assert __debug__
def write(tag,ar):pd.DataFrame(ar).to_csv(O/f'{tag}.csv',index=False,float_format='%.10g')
def err(p,y):return np.sqrt(np.mean((p-y)**2))
prev=[];lag=[];bracci=[];mat=[]
for m in ['TR','USA','EU']:
    sel=pd.read_csv(W/f'{m}_decisioni.csv')
    st=pd.read_csv(W/f'{m}_esiti.csv').query("periodo=='lungo'")
    for (s,k),a in st.groupby(['scenario','regola']):
        for g,b in [('catalogo',a[a.gruppo=='FULL']),('meta',a[a.gruppo!='FULL'])]:
            bracci.append(dict(area=m,scenario=s,regola=k,gruppo=g,**b[['due_budget','congiunte','scostamenti','incroci','verifiche','ordini']].sum().to_dict()))
    with np.load(Z/f'{m}_nav.npz') as z,np.load(W/f'{m}_pesi.npz') as db:
        days=z['days']
        for g in G:
            name=dict(area=m,gruppo=g)
            with np.load(W/f'{m}_{g}_fit.npz') as a:
                y=obiettivo(z[f'lungo_{g}_c1_Z'],a['h'])
                u=np.isfinite(y[:,0])&np.isfinite(a['pred'][:,0])
                Y=y[u];P=a['pred'][u];B=a['base'][u];ev=Y[:,0]==1
                assert ev.any()
                row=dict(**name,n=len(Y),eventi=ev.sum(),perdita_media=100*Y[ev,1].mean())
                for tag,p in [('storica',B),('adattiva',P)]:
                    row.update({tag+'_brier':np.mean((p[:,0]-Y[:,0])**2),
                                tag+'_rmse_gravita_pp':100*err(p[ev,1],Y[ev,1]),
                                tag+'_rmse_perdita_pp':100*err(p.prod(1),np.nan_to_num(Y[:,1])),
                                tag+'_stima_gravita_pp':100*p[ev,1].mean()})
                prev.append(row)
            scelta=sel[sel.gruppo==g]
            valid=((scelta.n>=12)&(scelta.forti>=2)).values
            pred=db[g+'_ritardo'][valid,1:]*10000;real=db[g+'_esito'][valid,1:]*10000
            assert np.isfinite(pred).all()
            for k,ix in [('tutte',slice(None))]+list(zip(V[1:],range(len(V)-1))):
                p=pred[:,ix];y1=real[:,ix]
                lag.append(dict(**name,regola=k,mesi=len(y1),n=y1.size,rmse_zero_pb=err(0,y1),rmse_stima_pb=err(p,y1),
                         mae_zero_pb=abs(y1).mean(),mae_stima_pb=abs(p-y1).mean(),media_pb=y1.mean(),stima_pb=p.mean()))
            msk=scelta.t.between(24,46)
            for k in SC:
                a=scelta[k]
                mat.append(dict(**name,regola=k,ammessi=valid.sum(),diverso_Z=(a!='Z').sum(),finestra23=(a[msk]!='Z').sum(),
                             diverso_N=(a!=scelta.N).sum(),diverso_L=(a!=scelta.L).sum(),diverso_C=(a!=scelta.C).sum(),
                             diverso_P=(a!=scelta.P).sum(),**{'scelte_'+j:(a==j).sum() for j in V}))
write('previsioni',prev);write('ritardo',lag);write('esecuzione',bracci);write('selezione',mat)
print(pd.DataFrame(prev).query("gruppo=='FULL'").round(5).to_string(index=False))
print(pd.DataFrame(lag).query("gruppo=='FULL' and regola=='tutte'").round(3).to_string(index=False))
