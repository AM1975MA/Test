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
    # Confronto delle sedute di stallo con contatore sequenziale, sia con
    # massimo ereditato dal 2020 sia con massimo inizializzato a gennaio 2022.
    for start,label in [(0,'stallo36'),(mo[24],'stallo36_locale')]:
        picco=0.;conta=0
        for i in range(start,mo[60]+1):
            if nav[i]>=picco:picco=nav[i];giorno=i
            if i>mo[24] and i-giorno>=63:conta+=1
        assert conta==x[label]
    # Posizione aperta alla seduta 25. Dopo cinque sedute il prezzo di
    # ingresso entra ancora nella distanza, dopo sei è escluso.
    import rischio as a
    n=48
    mercato=dict(days=np.arange(n),bm=2,ix=np.arange(3),
        op=np.tile([100.,200.,30.],(n,1)),lo=np.tile([90.,180.,28.],(n,1)),
        pc=np.tile([100.,200.,30.],(n,1)),ok=np.ones((n,3),bool),
        med=np.full((n,3),1000.),vol=np.full((n,3),1000.))
    mercato['op'][25,0]=110.
    serie=a.stati(mercato)
    larg,incerto,accel=serie
    assert (larg[:22]==.09).all() and (larg[22:26]==.065).all()
    assert np.isclose(larg[26,0],max(.065,.3*np.sqrt(20)/21))
    assert incerto.all()
    mercato['ok'][27,1]=False
    assert (a.stati(mercato)[0][28:,1]==.09).all()
    eta=np.arange(25,32)
    entrate=np.array([25])
    bm0=np.full(7,89.)
    stile=np.full(n,4)
    def stop(st=stile):return a.cumulata(mercato,serie,st,entrate,eta-1,eta,np.zeros(7,int),bm0)
    soglia,alzata,dati=stop()
    assert soglia[0]==89. and (dati[1:6,4]==110.).all() and dati[-1,4]==100.
    assert np.isclose(soglia[1],110.*.935)
    assert not stop(stile*0)[1].any()
    accel[25,0]=True
    assert np.isclose(stop()[0][1],110.*(1.-1.5*.065))
    accel[25,0]=False
    z=dati[alzata]
    a.traccia(mercato,z,[z,z[:1]])
    for i,nome in enumerate(['data_h','data_k','id','origine','picco','distanza','giornaliera','soglia','esclusivo']):
        alt=z.copy();alt[0,i]+=.01
        prove.append(rileva(nome,a.traccia,mercato,alt,[z]))
    prove.append(rileva('traccia_omessa',a.traccia,mercato,z[1:],[z]))
    # Ottanta quote a 100 da vendere, con richiesta per un altro titolo.
    # Su un saldo di 10.000 si rinviano 25 quote e si vendono le restanti 55.
    evento=np.array([[30.,31.,0.,1.,80.,0.,25.,10000.]])
    one=np.ones(n)
    def verifica(z=evento,st=stile,vendute=55):
        return a.parziali(mercato,serie,st,z,np.tile([1,0],(n,1)),np.tile([1.,0.],(n,1)),
                          np.tile([1.,0.],(n,1)),one,1,0,.1,np.array([31]),np.array([0]),np.array([80.]),
                          10000*one,np.array([31]),np.array([0]),np.array([-vendute]),np.array([False]),np.array([False]))
    assert verifica()==(1,0)
    for i,nome in enumerate(('piano','asta','detenuto','candidato','avute','target','rinviate','saldo')):
        alt=evento.copy();alt[0,i]+=1
        prove.append(rileva(nome,verifica,alt))
    for nome,kwargs in [('doppia',dict(z=np.vstack((evento,evento)))),('stile',dict(st=one)),
                        ('vendute',dict(vendute=54))]:
        prove.append(rileva(nome,lambda:verifica(**kwargs)))
    accel[30,1]=True
    prove.append(rileva('nuovo_in_accelerazione',verifica))
    accel[30,1]=False;incerto[30,1]=False
    prove.append(rileva('nuovo_stabile',verifica))
    accel[30,0]=True
    assert verifica()==(1,0)
    prove.append(rileva('nessuna_deroga_T',verifica,evento,3*one))
    assert len(set(prove))==len(prove)==38
    return dict(area=m,mesi=82,anomalie=len(prove),rilevate=len(prove),sfuggite=0)
if __name__=='__main__':
    rows=[collaudo(m) for m in ['TR','USA','EU']]
    v.scrivi(Path(__file__).with_name('collaudo.csv'),rows)
    print(rows)
