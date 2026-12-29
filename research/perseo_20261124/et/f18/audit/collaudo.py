"""Perturbazioni del solo controllo in memoria. I file storici restano in sola lettura."""
from pathlib import Path
import numpy as np
import verifica as v

assert __debug__
def rileva(label,fn,*args):
    try:fn(*args)
    except AssertionError:return label
    raise AssertionError('Errore artificiale sfuggito: '+label)

def collaudo(m):
    base,p,d,mo=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    with np.load(f'sim13r/{m}_piani.npz') as z:Z=tuple(z['FULL_Z_'+key] for key in ('ids','w','q'))
    with np.load(f'sim13r/{m}_nav.npz') as z:nav=z['lungo_FULL_c1_Z']
    with np.load(f'sim13r/{m}_ordini.npz') as z:od=z['lungo_FULL_c1_Z']
    with np.load('orig/work/W31/privato/distanze/FULL_I.npz') as z:dist=z[m]
    with np.load(f'orig/run/{m}_rischionav.npz') as z:h=z['lungo_FULL_c1_H_EJ'][mo]
    forti=h[1:]/h[:-1]>=1.1
    mass=v.tetto(p,base,'FULL',*Z[:2])
    def conto(s,a):v.conto(p,'c1',0,*Z,base['FULL_br'],mass,dist,s,a)
    conto(nav,od)
    x=v.misura(nav,od,d,mo,forti)
    # Le commissioni su mo[t] sono incluse nel mese t. Controllo separato per ogni intervallo.
    cf=np.array([od['fee'][(od['day']>=b)&(od['day']<e)].sum()/nav[b]*100 for b,e in zip(mo,mo[1:])])
    assert abs(x['costo82']-cf.sum())<1.e-9
    assert abs(x['costo22']-cf[24:47][~forti[24:47]].sum())<1.e-9
    prove=[]
    for nome in ('fee','price','qty','day','nav','prefisso_nav','prefisso_ordini','stop','limite_volume'):
        s,a=nav.copy(),od.copy()
        if 'nav' in nome:s[100]+=.01
        elif nome=='prefisso_ordini':a['fee'][0]+=.01
        elif nome=='day':a['day'][0]=0
        elif nome=='stop':a['stop'][np.flatnonzero(a['qty']>0)[0]]=1
        elif nome=='limite_volume':
            u=np.flatnonzero(a['qty']>0)[0]
            a['qty'][u]+=1.e8
            a['fee'][u]=1.+a['qty'][u]*a['price'][u]*.0015
        else:a[nome][0]+=.5
        if nome.startswith('prefisso'):prove.append(rileva(nome,v.prefisso,s,a,nav,od,mo[48],0,1))
        else:prove.append(rileva(nome,conto,s,a))
    def trasmetti(pl):v.trasmissione(p,base,'FULL',mo,pl)
    pl={k:Z for k in v.CONTROLLI+v.F18}
    trasmetti(pl)
    # Un dimezzamento sul mese intero, da h, è ammesso dal controllo strutturale.
    ix=np.flatnonzero((Z[2][:,0]>0)&~np.isin(np.arange(len(d)),mo))[0]
    t=np.searchsorted(mo,ix)-1
    sl=slice(mo[t]+1,mo[t+1])
    red=Z[2].copy()
    red[sl,0]*=.5
    trasmetti(dict(pl,E=(*Z[:2],red),P=(*Z[:2],red)))
    for nome in ('primo','peso','indice','P_senza_E','E_senza_P','taglio_errato','giorno_errato','quota_S'):
        ip,wp,qp=tuple(x.copy() for x in Z)
        err=dict(pl)
        if nome in ('primo','peso','indice'):
            i=np.flatnonzero(wp[:,0]>0)[0]
            if nome=='primo':ip[i,0]=(ip[i,0]+1)%len(p['ix'])
            if nome=='peso':wp[i,0]*=.95
            if nome=='indice':qp[i]=[0.,.25 if qp[i,1]==0. else 0.]
            err['L']=(ip,wp,qp)
        elif nome in ('P_senza_E','E_senza_P','quota_S'):
            err[nome[0] if nome[0] in 'PE' else 'S']=(ip,wp,red)
        else:
            if nome=='taglio_errato':qp[sl,0]*=.75
            if nome=='giorno_errato':qp[mo[qp[mo,0]>0],0]*=.5
            err['E']=err['P']=(ip,wp,qp)
        prove.append(rileva(nome,trasmetti,err))
    assert len(set(prove))==17
    return dict(area=m,mesi=82,anomalie=17,rilevate=len(prove),sfuggite=0)
if __name__=='__main__':
    rows=[collaudo(m) for m in ['TR','USA','EU']]
    v.scrivi(Path(__file__).with_name('collaudo.csv'),rows)
    print(rows)
