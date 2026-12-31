"""Esame descrittivo, dopo i risultati, del valore previsto dal selettore sui soli casi effettivamente stimabili."""
from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,'f23')
from criteri import G,eta
rows=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:days=e['days'];mo=e['mo']
    for g in G:
        with np.load(f'sim26/{m}/{g}_conti.npz') as z:
            h=z['h'];conv=z['convalida'];t=np.searchsorted(mo,h,'right')-1;ready=conv[t,0]>=12
            choice=z['scelte'];pred=z['pred'].reshape(-1,2,2);y=z['y'].reshape(-1,2,2)
            for i,sc in enumerate(['c1','c2']):
                age=eta(z[sc+'_O'])
                live=(age[h-1]>=63)&ready&(h+i+1+21<len(age))
                ix=live&(choice!='O');j=(choice[ix]=='D').astype(int)
                p=pred[ix,i,j]*1e4;actual=y[ix,i,j]*1e4
                assert (p>10).all() and np.isfinite(actual).all()
                row=dict(area=m,gruppo=g,scenario=sc,prima_stima=str(days[h[ready][0]])[:7] if ready.any() else '',
                         utilizzabili=live.sum(),azioni=ix.sum(),media=(conv[t[ix],3]==0).sum(),ridge1=(conv[t[ix],3]==1).sum(),
                         ridge10=(conv[t[ix],3]==2).sum(),guadagni=(actual>1e-7).sum(),perdite=(actual< -1e-7).sum())
                if ix.any():
                    row.update(stimato_pb=p.mean(),realizzato_pb=actual.mean(),errore_pb=(p-actual).mean(),mae_pb=np.abs(p-actual).mean(),
                               mediana_pb=np.median(actual),minimo_pb=actual.min(),massimo_pb=actual.max())
                if len(actual)>1:row.update(mese_peggiore=str(days[h[ix][actual.argmin()]])[:7],senza_peggiore_pb=(actual.sum()-actual.min())/(len(actual)-1))
                rows.append(row)
pd.DataFrame(rows).to_csv('f26/risultati/calibrazione.csv',index=False,float_format='%.10g')
print(pd.DataFrame(rows).query("gruppo=='FULL'").round(2).to_string(index=False))
