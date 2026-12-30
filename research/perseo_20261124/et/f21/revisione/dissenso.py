"""Confronto fra selettori nel 2022–24, sia come regole, sia sui conti continui."""
from collections import Counter
import numpy as np
from math import log
from riesame import AREE, GRUPPI, SCENARI, distanza, save

def esamina(m):
    totals={}
    with np.load(f'sim21/{m}_nav.npz') as nav,np.load(f'sim21/{m}_piani.npz') as plans,np.load(f'sim21/{m}_scelte.npz') as models:
        mo=np.unique(nav['days'].astype('datetime64[M]'),return_index=True)[1]
        for group in GRUPPI:
            scope='catalogo' if group=='FULL' else 'metà'
            for sc in SCENARI:
                lag=int(sc[-1])
                fit=f'{group}_c{lag}_'
                book=f'lungo_{group}_{sc}_'
                g=nav['lungo_'+fit+'g']
                age=distanza(g)
                wa,wp=(plans[fit+k+'_w'] for k in 'AP')
                sa,sp=(plans[fit+k+'_stile'] for k in 'AP')
                ia,ip=(models[fit+k+'_pick'] for k in 'AP')
                va,vp=(nav[book+k] for k in 'AP')
                weight=(wa!=wp).any(1)
                style=np.where(sa==2,1,sa)!=np.where(sp==2,1,sp)
                for t in range(24,60):
                    start,end=mo[t:t+2]
                    stalled=bool(age[start-1]>=63)
                    key=(m,sc,scope,int(stalled))
                    row=totals.setdefault(key,Counter())
                    diff=bool(ia[t]!=ip[t])
                    wd=bool(weight[start:end].any())
                    sd=bool(style[start:end].any())
                    changed=wd or sd
                    assert diff or not changed
                    # Rendimenti tra le aperture di prima possibile applicazione dei due piani.
                    a,b=start+lag,end+lag
                    gap=1.e4*(log(vp[b]/vp[a])-log(va[b]/va[a]))
                    row.update(dict(mesi=1,scelta_diversa=int(diff),peso_diverso=int(wd),
                                    difesa_diversa=int(sd),piano_diverso=int(changed),
                                    piano_diverso_P_meglio=int(changed and gap>1.e-8),
                                    piano_diverso_P_peggio=int(changed and gap < -1.e-8),
                                    differenza_pb=gap,differenza_piani_diversi_pb=gap*changed))
    out=[]
    for (m,sc,scope,stall),d in totals.items():
        row=dict(area=m,scenario=sc,gruppo=scope,stallo_g=stall,**d)
        count=1 if scope=='catalogo' else 30
        for k in ('differenza_pb','differenza_piani_diversi_pb'):
            row[k]/=count
        out.append(row)
    for sc in SCENARI:
        for scope in ('catalogo','metà'):
            subset=[x for x in out if x['scenario']==sc and x['gruppo']==scope]
            assert sum(x['mesi'] for x in subset)==36*(1 if scope=='catalogo' else 30)
    return out

if __name__=='__main__':
    data=[row for area in AREE for row in esamina(area)]
    save(data,'dissenso.csv')
