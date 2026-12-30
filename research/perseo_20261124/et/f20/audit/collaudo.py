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
    def trasmetti(G):v.trasmissione(p,base,'FULL',Z,G)
    trasmetti(Z)
    for nome in ('primo','secondo','peso','indice','quota'):
        ip,wp,qp=tuple(x.copy() for x in Z)
        i=np.flatnonzero(wp[:,1]>0)[0]
        if nome=='primo':ip[i,0]=(ip[i,0]+1)%len(p['ix'])
        if nome=='secondo':ip[i,1]=(ip[i,1]+1)%len(p['ix'])
        if nome=='peso':wp[i,0]*=.95
        if nome=='indice':qp[i,1]=.25 if qp[i,1]==0. else 0.
        if nome=='quota':qp[i,0]=.25 if qp[i,0]==0. else 0.
        prove.append(rileva(nome,trasmetti,(ip,wp,qp)))
    # Due sospensioni sintetiche, con uno stop nell'ultima seduta della prima.
    def sospensioni(k=(5,10),durate=(3,1),attese=(5,6,10),t=(4,6,8),stop=(0,1,0)):
        return v.sospensioni(np.array(k),np.array(durate),np.array(attese),1,0,20,
                             np.array(t),np.array(stop,dtype=bool),np.array([6]))
    v.assert_same(sospensioni(),[2,1])
    for nome,patch in [
        ('giorno_ripetuto',dict(attese=(5,5,10))),
        ('manca_primo',dict(attese=(6,10))),
        ('salto',dict(attese=(5,7,10))),
        ('stop_ignorato',dict(attese=(5,6,7,10))),
        ('eccesso',dict(attese=(5,6,10,11))),
        ('durata',dict(durate=(2,1))),
        ('evento_doppio',dict(k=(5,5))),
        ('ordine_ordinario',dict(stop=(0,0,0))),
        ('omessa',dict(attese=(5,6))),
        ('rinvio_senza_scelta',dict(durate=(0,1))),
        ('data_precoce',dict(attese=(4,5,6,10)))]:
        def prova():sospensioni(**patch)
        prove.append(rileva(nome,prova))
    # Conto minimo. Ottanta quote a 100, liquidità 2.000 e acquisto proposto di 47 quote a 200.
    n=10
    one=np.ones(n)
    dati={'bm':2,'days':np.arange(n),'op':np.tile([80.,150.,50.],(n,1)),
          'pc':np.tile([100.,200.,60.],(n,1))}
    def coppia(e):
        v.rotazioni(dati,np.tile([1,0],(n,1)),np.tile([1.,0.],(n,1)),np.tile([1.,0.],(n,1)),
                    one,e,np.array([5]),np.array([0]),np.array([80.]),2000*one,10000*one,
                    np.array([3]),np.array([0]),np.array([True]))
    evento=np.array([[4.,5.,0.,1.,10000.,8000.,9400.,2000.,.25,3.]])
    coppia(evento)
    for i,nome in enumerate(('detenuto','candidato','capitale','riduzione','aumento','cassa','profitto'),2):
        errore=evento.copy()
        errore[0,i]+=1.
        prove.append(rileva(nome,coppia,errore))
    # Al giorno 30 il dodicesimo evento di Z ha concluso l'orizzonte e la separazione.
    # Al giorno 29 anche una sola seduta in meno vieta di agire sulla stima.
    mercato={'days':np.arange(60),'mo':np.array([0,29,30,59])}
    storia=np.zeros((12,9))
    storia[:,1]=np.arange(4,16)
    storia[:,0]=storia[:,1]-1
    def stima(rit=(0,3),ritardo=1):
        az=np.zeros((2,10))
        az[:,0]=[29,30]
        az[:,1]=az[:,0]+ritardo
        az[:,9]=rit
        v.requisiti(mercato,az,np.array([31]),storia,'B',f's{ritardo}',0)
    stima()
    prove.append(rileva('stima_prematura',stima,(3,3)))
    stima((0,0))
    prove.append(rileva('ritardo_errato',stima,(0,3),2))
    # Sette errori maturi il giorno 52, otto il giorno 53. Il giorno
    # di riferimento è quello del piano, non la successiva apertura.
    storia_lunga=np.vstack((storia,storia[:8].copy()))
    storia_lunga[12:,0]=np.arange(29,37)
    storia_lunga[12:,1]=np.arange(30,38)
    # Il primo evento a k=30 arriva ancora prima della stima, e non conta.
    # Una nona previsione a k=38 sposta il primo giorno utilizzabile al 53.
    storia_lunga=np.vstack((storia_lunga,storia_lunga[-1:].copy()))
    storia_lunga[-1,:2]=[37,38]
    mercato['mo']=np.array([0,29,30,52,53,59])
    def errori(regola,attesa):
        az=np.zeros((2,10))
        az[:,0]=[52,53]
        az[:,1]=az[:,0]+1
        az[:,9]=[attesa,1]
        v.requisiti(mercato,az,np.array([54]),storia_lunga,regola,'s1',0)
    errori('B',1)
    for k in 'ELVP':
        errori(k,0)
        prove.append(rileva('previsioni_insufficienti_'+k,errori,k,1))
    # Una desincronizzazione prima della prima scelta divergente
    # deve invalidare il confronto, anche se la cassa finale coincide.
    def coppie(modifica=''):
        az=np.zeros((2,10))
        az[:,0]=[50,100]
        az[:,1]=[51,101]
        az[:,9]=[1,3]
        b=az.copy()
        az[1,9]=0.
        perimetro={k:(az.copy(),nav.copy(),od) for k in 'ELV'}
        perimetro['B']=(b,nav,od)
        if modifica=='stato':perimetro['E'][0][1,7]+=.01
        if modifica=='rinvio_E':perimetro['E'][0][1,9]=5
        if modifica=='saldo':perimetro['L'][1][101]+=.1
        if modifica=='registro':perimetro['V']=(az[:1],nav,od)
        v.prefissi_coppie(perimetro,0,1)
    coppie()
    for patch in ('stato','rinvio_E','saldo','registro'):
        prove.append(rileva('coppie_'+patch,coppie,patch))
    assert len(set(prove))==len(prove)==42
    return dict(area=m,mesi=82,anomalie=len(prove),rilevate=len(prove),sfuggite=0)
if __name__=='__main__':
    rows=[collaudo(m) for m in ['TR','USA','EU']]
    v.scrivi(Path(__file__).with_name('collaudo.csv'),rows)
    print(rows)
