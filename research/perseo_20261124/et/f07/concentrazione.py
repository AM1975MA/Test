"""F07. Rilettura descrittiva dei mesi. Conti completi centrali, nessuna nuova scelta."""
from pathlib import Path
import numpy as np,pandas as pd,sys
D,U=map(Path,sys.argv[1:3])
mesi=[];test=[]
for area in ['TR','USA','EU']:
    with np.load(D/f'{area}_nav.npz') as z:
        d=pd.DatetimeIndex(z['days']);ix=np.flatnonzero(~d.to_period('M').duplicated())
        dt=(d[-1]-d[0]).days/365.2425
        h=z['lungo_FULL_c1_H'][ix];rh=np.diff(np.log(h))
        for r in 'HIFRPMTNLVDCABQS':
            y=z['lungo_FULL_c1_'+r][ix]
            a=np.diff(np.log(y));b=a-rh
            for t in range(82):
                start=t//12*12;end=min(start+12,82)
                den=y[end]-y[start]
                mesi.append(dict(area=area,regola=r,mese=d[ix[t]].strftime('%Y-%m'),inizio=y[t],fine=y[t+1],
                    utile=y[t+1]-y[t],rendimento=100*np.expm1(a[t]),differenziale_log=100*b[t],
                    quota_utile_annuo=100*(y[t+1]-y[t])/den if den>0 else np.nan))
            def confronto(mask):
                return 100*(np.exp(a[mask].sum()/dt)-np.exp(rh[mask].sum()/dt))
            mask=np.ones(82,bool)
            for tag,j in [('tutto',[]),('migliore_relativo',[b.argmax()]),('peggiore_relativo',[b.argmin()]),('dic_2023',[47])]+[
                (str(2020+i),list(range(i*12,min(82,(i+1)*12)))) for i in range(7)]:
                keep=mask.copy();keep[j]=False
                test.append(dict(area=area,regola=r,azzerato=tag,dal_mese=d[ix[j[0]]].strftime('%Y-%m') if len(j) else '',
                    mesi=len(j),delta_CAGR_stessa_durata=confronto(keep),delta_log_totale=100*b[keep].sum()))
for label,df in [('saldi_mensili',mesi),('dipendenza',test)]:
    frame=pd.DataFrame(df)
    for m,part in frame.groupby('area'):
        part.to_csv(U/(label+'_'+m+'.csv'),index=False,float_format='%.10g')
