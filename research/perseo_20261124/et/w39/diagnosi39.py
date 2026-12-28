"""Capacità previsiva, proposte e decisioni sul conto esterno. Non modifica le scelte."""
from pathlib import Path
import numpy as np,pandas as pd
P=Path(__file__).resolve().parent
Q=P/'privato'
def save(k,v):pd.DataFrame(v).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def priv(k,v):pd.DataFrame(v).to_csv(Q/(k+'.csv.gz'),index=False,compression=dict(method='gzip',mtime=0))
def load(q):return pd.read_csv(Q/(q+'.csv.gz'))
def media(y):return y.mean() if len(y) else np.nan
def perday(x,dates):
    if not len(x):return np.nan
    n=np.bincount(dates)
    return (x/n[dates]).sum()/(n>0).sum()
diag=[];local=[];steps=[];starts=[]
for path in sorted(Q.glob('dati_*.npz')):
    _,g,m=path.stem.split('_')
    with np.load(path) as a,np.load(Q/f'pred_{g}_{m}.npz') as ar,np.load(Q/f'pari_{g}_{m}.npz') as p:
        ix=a['ix'];held=a['held'][4];future=a['future'][4];use=a['use']&(a['pesi'][4]>0)
        y=a['y'][4];cost=a['fee'][4];delta=a['orders'][4]
        f=ar['fore'][4];pr=f[held.astype(int),np.arange(len(ix))[:,None],np.arange(2)]
        known=np.isfinite(pr[:,:,0]);valid=known&np.isfinite(y[:,:,0]);assert (use|~known).all()
        starts.append([m,g,*[ix[np.isfinite(f[z,:,:,0]).any(1)][0] for z in range(3)]])
        for h in range(2):
            for choice in range(2):
                role=('LE','VC')[h][choice]
                train=valid&(held==h)
                val=pr[:,:,choice][train];uni=f[2,:,:,choice][train];obs=y[:,:,choice][train]
                assert np.isfinite(uni).all()
                days=np.where(train)[0]
                rm=[np.sqrt(perday((obs-r)**2,days)) for r in (val,uni,0)]
                diag.append([m,g,role,len(days),len(np.unique(days)),*rm,media(obs),media(cost[:,:,choice][train]),media(delta[:,:,choice][train]),
                    media(obs>0)*100,(val>5).sum(),media(obs[val>5]),media(obs[val<=5])])
        # Scelta isolata sul conto di riferimento, una sola azione per data.
        scores=np.where(np.isfinite(pr[:,:,:2]),pr[:,:,:2],-np.inf).reshape(len(ix),4)
        col=scores.argmax(1)//2;action=scores.argmax(1)%2;mx=scores.max(1);go=mx>5
        row=np.arange(len(ix));v=y[row,col,action]
        for tag,mask in [('agisci',go),('mantieni',~go)]:
            j=row[mask&np.isfinite(mx)&np.isfinite(v)]
            other=y[j,col[j],1-action[j]]
            local.append([m,g,tag,len(j),media(mx[j]),media(v[j]),media(other),media(v[j]>0)*100,media(cost[j,col[j],action[j]]),media(delta[j,col[j],action[j]])])
        inv=p['stati'];actions=p['azioni']
        for k,tag in enumerate(p['nomi']):
            own=(inv[k,:,None]&(1<<np.array([0,1])))>0
            sig=actions[k];counts=np.bincount((sig[sig>0]-1)%4,minlength=4)
            steps.append([m,g,tag,use.sum(),(use&held).sum(),(use&(held!=future)).sum(),(use&(held!=own)).sum(),(sig>0).sum(),*counts])
D=pd.DataFrame(diag,columns='area gruppo azione casi date RMSE_stato RMSE_comune RMSE_zero beneficio_pb spese_pb ordini positivi_pct sopra5 netto_sopra5 netto_sotto5'.split())
priv('errori',D)
rows=[]
for (m,role),t in D.groupby(['area','azione']):
    u=t[t.gruppo!='FULL'];v=t[t.gruppo=='FULL'].iloc[0].to_dict()
    v.update(migliora_comune=(u.RMSE_stato<u.RMSE_comune).sum(),migliora_zero=(u.RMSE_stato<u.RMSE_zero).sum())
    rows.append(v)
save('errori',rows)
S=pd.DataFrame(steps,columns='area gruppo metodo casi detenuti cambi_prima_apertura scarti_inventario segnali V E C L'.split())
save('attivazioni',S)
lc=pd.DataFrame(local,columns='area gruppo decisione casi previsto_pb esito_pb alternativa_pb favorevoli_pct spese_pb ordini'.split())
priv('scartate',lc);save('scartate',lc[lc.gruppo=='FULL'])
save('avvio',pd.DataFrame(starts,columns='area gruppo assente detenuto comune'.split()))
d=pd.concat([load('interventi'),load('interventiB')],ignore_index=True)
assert len(d)>0 and not d.duplicated(['area','gruppo','metodo','data']).any()
assert (d.azione.isin(['V','C'])==d.detenuto).all()
d['ambito']=np.where(d.gruppo=='FULL','catalogo','meta')
d['rotazione']=d.venduto*d.acquistata
d['evitato']=d.comprato_senza*(1-d.comprato)
d['cambio_stato']=(d.apertura!=d.detenuto).astype(int)
d['matura']=d.beneficio_pb.notna().astype(int)
d['positivo']=(d.beneficio_pb>1.e-9).astype(int);d['negativo']=(d.beneficio_pb< -1.e-9).astype(int)
def aggregate(d,keys):
    return d.groupby(keys).agg(segnali=('azione','size'),maturi=('matura','sum'),positivi=('positivo','sum'),negativi=('negativo','sum'),
        previsto_pb=('previsto_pb','mean'),beneficio_pb=('beneficio_pb','mean'),mediana_pb=('beneficio_pb','median'),spese_pb=('spese_pb','mean'),
        ordini=('ordini','mean'),stato_diverso=('cambio_stato','sum'),vendite=('venduto','sum'),acquisti_alternativa=('acquistata','sum'),rotazioni=('rotazione','sum'),
        acquisti_evitati=('evitato','sum'),segnali_successivi_diversi=('altre_modifiche','sum')).reset_index()
save('decisioni',aggregate(d,['area','ambito','metodo','azione']))
save('benefici',aggregate(d,['area','ambito','metodo']))
u=d[d.gruppo=='FULL'].copy();u['anno']=u.data.str[:4]
save('per_anno',aggregate(u,['area','anno','metodo']))
print('Interventi sotto verifica',len(d),'maturi',d.matura.sum())
