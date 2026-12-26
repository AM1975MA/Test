"""Diagnosi sui volumi di giornata dopo aver chiuso i conti. Nessun input alla strategia."""
from pathlib import Path
import numpy as np
import pandas as pd

W=Path(__file__).resolve().parent
def run():
    with np.load(W.parent/'conto_TR/barre.npz') as z:
        op,lo,hi,cl,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
        med=z['med']
    with np.load(W.parent/'conto_TR/assi.npz') as a:
        dates=pd.DatetimeIndex(a['dates'])
        names=a['names']
    rows=[];detail=[]
    with np.load(W/'TR_ordini.npz') as z:
        for key in ['R10_UNICA','H_E0414','H_S11','Esteso','Locale']:
            for sc in ['base','ritardo1','combinato']:
                f=z[key+'_'+sc]
                i,j=f['day'].astype(int),f['id'].astype(int)
                assert np.all(f['qty']==np.rint(f['qty']))
                same=np.isclose(op[i,j],f['price'],rtol=1.e-10,atol=1.e-8)
                assert np.all(same|(f['stop']>0))
                valid=(obs[i,j]==1)&(vol[i,j]>0)&(lo[i,j]>0)&(hi[i,j]>=lo[i,j])&(cl[i,j]>0)&(op[i,j]>0)&(op[i,j]<=hi[i,j]+1.e-6)&(op[i,j]>=lo[i,j]-1.e-6)
                df=pd.DataFrame(dict(seduta=dates[i],isin=names[j],n=1,acquisti=np.maximum(f['qty'],0.),vendite=np.maximum(-f['qty'],0.),stop=f['stop'],volume=vol[i,j],mediana=med[i,j],valida=valid))
                a=df.groupby(['seduta','isin']).agg(dict(n='sum',acquisti='sum',vendite='sum',stop='sum',volume='first',mediana='first',valida='min')).reset_index()
                a['lorde']=a.acquisti+a.vendite
                a['quota_pct']=100*a.lorde/a.volume.where(a.volume>0)
                c=a.quota_pct
                p=c.dropna()
                assert int(a.n.sum())==len(f)
                if sc=='combinato':assert (a.acquisti<=np.floor(a.mediana*.01)).all()
                detail.append(a.assign(modello=key,scenario=sc))
                rows.append(dict(modello=key,scenario=sc,ordini=len(f),titolo_sedute=len(a),volume_nullo_o_mancante=c.isna().sum(),
                        barra_non_valida=(~a.valida).sum(),oltre_1pct=(c>1).sum(),oltre_5pct=(c>5).sum(),
                        oltre_10pct=(c>10).sum(),oltre_100pct=(c>100).sum(),acquisti_oltre_5pct=(a.acquisti>.05*a.volume.where(a.volume>0)).sum(),
                        vendite_oltre_5pct=(a.vendite>.05*a.volume.where(a.volume>0)).sum(),
                        stop_oltre_5pct=((a.stop>0)&(a.vendite>.05*a.volume.where(a.volume>0))).sum(),
                        mediana_pct=p.median(),p95_pct=p.quantile(.95),massimo_pct=p.max()))
    out=pd.DataFrame(rows)
    out.to_csv(W/'conto_volumi.csv',index=False)
    pd.concat(detail,ignore_index=True).to_csv(W/'conto_volumi_privato.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print(out.round(3).to_string(index=False))
if __name__=='__main__':run()
