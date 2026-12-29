"""Contributi in punti composti, prezzi e volumi storici fissi, solo catalogo TR."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import S
from contextlib import ExitStack
from segnali import NUOVE
T,Z,H,W,O=map(Path,sys.argv[1:])
with np.load(T/'TR_mercato.npz') as x:
    mo=x['mo'];op=x['op'];div=x['div'];bm=int(x['bm']);days=x['days']
n=len(days)
a=pd.read_csv(O/'mensili.csv').query("area=='TR'")
strong=a.forte.values.astype(bool);i=np.arange(82)
masks={'ord22':(~strong)&(i>=24)&(i<47),'ord47':(~strong)&(i<47),'forti':strong,'intero':i>=0}
names=['indice','altri','prezzo_stop','altri_prezzi','fisso','variabile']
rows=[];mon=[];sizes=[]
def calc(v,o):
    ids,j=np.unique(o['id'].astype(int),return_inverse=True)
    t=o['day'].astype(int);q=o['qty'];p=o['price'];st=o['stop']==1
    pos=np.zeros((n,len(ids)));np.add.at(pos,(t,j),q)
    pos=pos.cumsum(0);assert pos.min()>=0
    pnl=pos[:-1]*(np.diff(op[:,ids],axis=0)+div[1:,ids])
    def cash(v):return np.bincount(t,weights=v,minlength=n)[:-1]
    slip=q*(op[t,ids[j]]-p)
    fees=abs(q*p)*S[sc][2]/10000.
    assert abs(o['fee']-1-fees).max()<1e-9
    parts=np.column_stack([pnl[:,ids==bm].sum(1),pnl[:,ids!=bm].sum(1),cash(slip*st),cash(slip*~st),-cash(np.ones(len(t))),-cash(fees)])
    assert abs(parts.sum(1)-np.diff(v)).max()<1e-7
    pts=100*np.add.reduceat(parts,mo[:-1],axis=0)/v[mo[:-1],None]
    rr=v[mo[1:]]/v[mo[:-1]]-1
    np.testing.assert_allclose(pts.sum(1),100*rr,rtol=0,atol=1e-8)
    cnt=np.add.reduceat(cash(np.ones(len(t))),mo[:-1])
    # Prezzo stop antecedente allo slittamento. Separare il tragitto intraday dal puro slittamento.
    s0=S[sc][3]/10000.
    assert (q[st]<0).all()
    sl=np.where(st,q*p*s0/(1-s0),0.)
    # Peso di ogni operazione sul capitale mensile. Importo rispetto al NAV pre-asta della seduta.
    mt=np.searchsorted(mo,t,'right')-1
    frac=abs(q*p)/v[t]
    for tag,mask in masks.items():
        # Ciascun movimento è ponderato per il capitale all'inizio del mese selezionato.
        weights=np.r_[1.,np.cumprod(1+rr[mask])[:-1]]
        mix=weights@pts[mask];tot=100*((1+rr[mask]).prod()-1)
        assert abs(mix.sum()-tot)<1e-7
        wc=np.zeros(82);wc[mask]=weights*100/v[mo[:-1][mask]];fac=wc[mt]
        slitt=fac@sl
        assert abs(fac@o['fee']+mix[4:].sum())<1.e-7
        bins=np.searchsorted([.01,.05,.20],frac,side='right')
        for u,lab in enumerate(['meno_1','1_5','5_20','da_20']):
            ok=mask[mt]&(bins==u)
            sizes.append(dict(scenario=sc,regola=k,segmento=tag,taglia=lab,n=ok.sum(),stop=st[ok].sum(),
                 acquisti=(q[ok]>0).sum(),negoziato=fac[ok]@abs(q[ok]*p[ok]),costo=fac[ok]@o['fee'][ok]))
        rows.append(dict(scenario=sc,regola=k,segmento=tag,n_ordini=cnt[mask].sum(),stop=st[mask[mt]].sum(),totale=tot,
            slittamento_stop=slitt,movimento_stop=mix[2]-slitt,
            movimenti=mix[:2].sum(),scarto_eseguiti=mix[2:4].sum(),costi=mix[4:].sum(),**dict(zip(names,mix))))
    if sc=='c1' and k in 'ZPhCMSABDVXYRN':
        for t,dt in enumerate(days[mo[:-1]]):
            mon.append(dict(regola=k,mese=str(dt)[:7],ordinario22=int(masks['ord22'][t]),forte=int(strong[t]),ordini=cnt[t],rendimento=rr[t]*100,**dict(zip(names,pts[t]))))
for path,ls in [(Z,['Z']),(H,['h']),(W,NUOVE)]:
    with np.load(path/'TR_nav.npz') as nav,np.load(path/'TR_ordini.npz') as od:
        for sc in S:
            for k in ls:
                kk=f'lungo_FULL_{sc}_{k}'
                calc(nav[kk],od[kk])
for tag,r in [('costi_TR',rows),('taglie_TR',sizes),('costi_mensili_TR',mon)]:
    pd.DataFrame(r).to_csv(O/(tag+'.csv'),index=False,float_format='%.10g')
print(pd.DataFrame(rows).query("scenario=='c1' and regola in ['Z','P','h','S','C','Y','R'] and segmento=='ord22'").round(5).to_string(index=False))
