"""Rieseguire dopo dati/replica_locale.py. I tagli contabili riguardano il motore con segnali prefissati."""
import attribuzione as a
import f03, numpy as np,sys
from pathlib import Path
m=sys.argv[1]
base=Path(sys.argv[2])
raw=a.data
def local(path,keys):
    path=str(path);s=path.split('/')
    if path.startswith('W19/privato/piani/'):path=base/s[-2]/s[-1]
    elif path.startswith('W23/privato/'):path=base/s[-1].split('_')[0]/'s11.npz'
    return raw(path,keys)
a.data=local
plans=a.allplans(m,a.G)
days,ix,lookup,q,arrays,vol=a.market(m,plans)
sim=f03.prenotata(m,q,arrays,vol)
ref=np.load('esiti/'+m+'_nav.npz')
ordini=np.load('esiti/'+m+'_ordini.npz')
rr=[]
for g,(book,mo,first,keep) in plans.items():
    with np.load(f'W31/privato/distanze/{g}_I.npz') as z:dist=z[m][:,ix]
    for name in ['H','BP','R']:
        ids,w,mode,br,cp,shock=book[name]
        for scenario in ['cap_rit','vol1']:
            c,lag,part,bp,slip=a.S[scenario]
            tag='_'.join([g,scenario,'prenotata',name])
            v=ref[tag];f=ordini[tag]
            for cut in ([48,72,76,82] if scenario=='cap_rit' else [82]):
                last=mo[cut]
                nav,ff,lim=sim(m,lookup[ids],w,mode,dist,cp,0,last,lag,bp,slip,1,part,shock)
                ff['id']=ix[ff['id']]
                assert np.array_equal(nav,v[:last+1]) and np.array_equal(ff,f[f['day']<last])
                rr.append(dict(area=m,gruppo=g,ramo=name,scenario=scenario,fino=str(days[last])[:10],nav=len(nav),ordini=len(ff),diversi=0))
f03.salva('filiera',rr)
print(m,len(rr),flush=True)
