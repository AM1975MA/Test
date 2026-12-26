"""Diagnosi dopo gli esiti. Datare gli eventi che hanno deciso il veto."""
import numpy as np,pandas as pd,sys
from pathlib import Path
B=Path(__file__).resolve().parent
W=B.parent/'W10'
sys.path.insert(0,str(W))
import conto
d=pd.DatetimeIndex(conto.carica('TR')['dates'])
mo=np.flatnonzero(~d.to_period('M').duplicated())
rows=[]
with np.load(W/'TR_obiettivi.npz') as z:
 for k in ['R10_UNICA','H_E0414']:
    ids,w,mode,br,cap,shock=[z[k+'_'+field] for field in ('ids','weights','mode','brake','cap','shock')]
    dist=conto.carica('TR')['dist'] if br.all() else .055
    v=conto.simula('TR',ids,w,mode,dist,cap,mo[27],mo[81],intere=1,slip=10,shock=shock)[0]
    for j in range(48,82):
        y=v[:mo[j-1]-mo[27]+1];dd=1-y/np.maximum.accumulate(y)
        t=np.argmax(dd);h=np.argmax(y[:t+1])
        rec=np.flatnonzero(y[t:]>=y[h])
        rows.append([k,d[mo[j]],d[mo[j-1]],d[mo[27]+h],d[mo[27]+t],dd[t]*100,d[mo[27]+t+rec[0]] if len(rec) else None,y[-1]])
x=pd.DataFrame(rows,columns='strategia mese fino picco minimo calo recupero saldo'.split())
x.to_csv(B/'episodi.csv',index=False)
print(x.drop_duplicates(['strategia','calo','recupero']).to_string(index=False))
p=x.pivot(index='mese',columns='strategia')
u=p.calo.H_E0414;ref=p.calo.R10_UNICA
print('divario agosto',100*(u.iloc[-3]-ref.iloc[-3]),'pb')
print('premio richiesto',(1-ref.iloc[17]/100)/(1-u.iloc[17]/100)-1)
