"""F04. Due scenari diagnostici per le barre europee prive di minimo. Le scelte restano fissate."""
import sys,inspect,os,numpy as np,pandas as pd
from pathlib import Path
import attribuzione as a
sys.argv[1:1]=['EU']
import f03
d=Path(sys.argv[2]).resolve()
base=Path(sys.argv[3]).resolve()
revised=Path(sys.argv[4]).resolve()
out=Path(sys.argv[5]).resolve()
out.mkdir(exist_ok=True,parents=True)
lag=int(sys.argv[6])
old=a.data
def alt(path,keys):
    parts=str(path).split('/')
    if parts[0]=='W19':path=d/parts[-2]/parts[-1]
    if parts[0]=='W23':path=d/parts[-1].split('_')[0]/'s11.npz'
    return old(path,keys)
rows=[]
for ref in (base,revised):
    if ref==revised:
        a.data=alt
        src=inspect.getsource(a.signals).replace('np.testing.assert_array_equal(r[:first],expected[:first])','pass')
        exec(src.replace("if name=='BP' or k in ['cap','br','shock']:","if k in ['cap','br','shock']:"),vars(a))
    plans=a.allplans('EU',a.G)
    days,ix,lookup,q,arrays,vol=a.market('EU',plans)
    with np.load(a.BASE/'EU.npz') as raw:
        k=raw['dates'].searchsorted(days)
        oo,lo,hi,cl=[raw[n][k][:,ix] for n in ('open','low','high','close')]
    mask=(vol>0)&(oo>0)&~(lo>0)
    # Sensibilità di esecuzione. Il minimo giornaliero viene usato solo per lo stop a soglia prefissata.
    test=arrays[1].copy();test[mask]=np.finfo(float).tiny
    engines={'base':f03.prenotata('EU',q,arrays,vol),'nessun_eseguito':f03.prenotata('EU',q,arrays,np.where(mask,0.,vol)),
             'stop_sempre':f03.prenotata('EU',q,(arrays[0],test,*arrays[2:]),vol)}
    with np.load(ref/'EU_nav.npz') as nav:
        for g,(book,mo,first,keep) in plans.items():
            with np.load(f'W31/privato/distanze/{g}_I.npz') as z:dist=z['EU'][:,ix]
            for scenario in ['cap_rit','vol1']:
                _,_,part,bp,slip=a.S[scenario]
                for name in ['BP','R','H','H_modoBP']:
                    ids,w,mode,br,cp,shock=book[name]
                    v0=nav['_'.join([g,scenario,'prenotata',name])]
                    for label,engine in engines.items():
                        v,f,_=engine('EU',lookup[ids],w,mode,dist,cp,0,mo[-1],lag,bp,slip,1,part,shock)
                        if label=='base':
                            np.testing.assert_array_equal(v,v0)
                            continue
                        x=a.metric(v0,days);y=a.metric(v,days)
                        rows.append(dict(calendario='esteso' if ref==revised else 'archiviato',giorni=lag,gruppo=g,scenario=scenario,ramo=name,ipotesi=label,diverso=int(not np.array_equal(v,v0)),CAGR_pp=y['CAGR']-x['CAGR'],MaxDD_pp=y['MaxDD']-x['MaxDD']))
df=pd.DataFrame(rows)
df.to_csv(out/f'verifica_minimi_{lag}.csv',index=False)
print(df.groupby(['calendario','ipotesi','ramo']).agg({'diverso':'sum','CAGR_pp':['min','max'],'MaxDD_pp':['min','max']}))
