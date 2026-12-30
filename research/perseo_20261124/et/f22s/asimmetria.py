"""Lettura descrittiva successiva delle code del vantaggio realizzato. Non usa le code per addestrare."""
from pathlib import Path
import numpy as np,pandas as pd
out=Path('f22s')
summary=pd.read_csv(out/'cataloghi.csv')
rows=[]
for m in ('TR','USA','EU'):
    with np.load(f'sim8/{m}_mercato.npz') as data:mo=data['mo']
    with np.load(f'sim3/{m}_nav.npz') as H:v=H['lungo_FULL_c1_H'][mo]
    for sc in ('c1','c2'):
        with np.load(f'sim22/{m}_FULL_{sc}_fit.npz') as a:
            z,y,p,R,Q=(a[k] for k in ('z','y','pred','rami','azioni'))
        t=np.searchsorted(mo,z[:,1],side='right')-1
        val=np.isfinite(p).all(1)&np.isfinite(y).all(1)
        for tag,w in [('82',t>=0),('36',(t>=24)&(t<60)),('ordinari',(t>=24)&(t<47)&(v[1:]/v[:-1]<1.1)[t]),('fuori36',(t<24)|(t>=60))]:
            use=w&val
            b=-1.e4*y[use,0];s=-1.e4*p[use,0]
            mid=1.e4*y[use,1]+b
            q=Q[use,-1]
            f=summary.query("area==@m and ritardo==@sc and finestra==@tag and stato=='tutte' and separati==0 and gruppo=='F22'").iloc[0]
            np.testing.assert_allclose(b.mean(),f.premio_intero_pb)
            np.testing.assert_allclose(np.mean((b-s)**2),f.mse)
            pos=b>1.e-7;neg=b< -1.e-7
            order=np.argsort(b);best=order[-3:];worst=order[:3]
            rank=pd.Series(s).rank(pct=True).to_numpy()
            assert np.isclose(pos.mean()*b[pos].mean()+neg.mean()*b[neg].mean(),b.mean())
            rows.append(dict(area=m,ritardo=sc,finestra=tag,n=len(b),migliori=pos.sum(),peggiori=neg.sum(),pari=len(b)-pos.sum()-neg.sum(),
                media=b.mean(),mediana=np.median(b),deviazione=b.std(),media_guadagni=b[pos].mean(),media_perdite=b[neg].mean(),
                senza_tre_migliori=b[order[:-3]].mean(),senza_tre_peggiori=b[order[3:]].mean(),senza_tre_per_lato=b[order[3:-3]].mean(),
                media_quadratica_quota_tre_migliori=(b[best]**2).sum()/(b**2).sum(),percentile_previsto_tre_migliori=100*rank[best].mean(),
                percentile_previsto_tre_peggiori=100*rank[worst].mean(),P_intero_tre_migliori=(q[best]==1).sum(),P_intero_tre_peggiori=(q[worst]==1).sum(),
                meta_migliore=(mid>np.maximum(b,0)+1.e-7).sum(),meta_oltre_lineare=(mid>b/2+1.e-7).sum(),meta_scarto_mediano=np.median(mid-b/2)))
pd.DataFrame(rows).to_csv(out/'code.csv',index=False,float_format='%.10g')
