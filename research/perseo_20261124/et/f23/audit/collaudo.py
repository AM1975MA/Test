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
    picco=0.;conta=0
    for i,x0 in enumerate(nav):
        if x0>=picco:picco=x0;giorno=i
        if i-giorno>=63:conta+=1
    assert conta==x['stallo82']
    # Un conto di 10.000 con 81 quote di prezzo 100 e cassa 1.900.
    # Il nuovo piano richiede 47 quote del secondo ETF a 200. Alla
    # prima seduta si cedono 40 quote e se ne comprano al massimo 23.
    import rotazioni as a
    n=48;one=np.ones(n);zero=np.array([],int)
    pm=dict(days=np.arange(n),bm=2,ix=np.arange(3),
        op=np.tile([100.,200.,30.],(n,1)),lo=np.tile([90.,180.,28.],(n,1)),
        pc=np.tile([100.,200.,30.],(n,1)),ok=np.ones((n,3),bool),
        med=np.full((n,3),1000.),vol=np.full((n,3),1000.))
    evento=np.zeros((1,24))
    evento[0,:10]=[30.,31.,0.,1.,10000.,8100.,9400.,1900.,0.,.5]
    traccia=np.array([[31,31,0,81,0,41,81,0,41],[31,31,1,0,47,23,0,47,23],
                      [31,32,0,81,0,41,41,0,41],[31,32,1,0,47,23,8,47,23]])
    def verifica(z=evento,tr=traccia,vendute=40,acquisti=8,seconda=15,allarme=False):
        return a.riscontro(pm,1,0,.1,np.tile([1,0],(n,1)),np.tile([1.,0.],(n,1)),
                          np.tile([1.,0.],(n,1)),one,10000*one,1900*one,
                          np.array([31,32,32]),np.array([0,0,1]),np.array([81.,81.-vendute,8.]),
                          np.array([30,31,31,32]),np.array([0,0,1,1]),np.array([81,-vendute,acquisti,seconda]),
                          np.zeros(4,bool),np.zeros(4,bool),np.array([allarme]),np.array([31]),z,tr,
                          nuovo=np.array([True,False,True,False]))
    assert verifica()['meta']==1 and verifica()['vincoli_giorni']==2
    for i,nome in enumerate(['data_h','data_k','id_originario','id_candidato','capitale','controvalore_origine',
                             'controvalore_candidato','cassa','guadagno','frazione']):
        alt=evento.copy();alt[0,i]+=1
        prove.append(rileva(nome,verifica,alt))
    for i,nome in enumerate(['inizio','asta','strumento','detenute','integrale','limite','posizione',
                             'obiettivo_oggi','modulato_oggi']):
        alt=traccia.copy();alt[3,i]+=1
        prove.append(rileva(nome,verifica,evento,alt))
    for nome,kwargs in [('traccia_omessa',dict(tr=traccia[1:])),('doppia',dict(z=np.vstack((evento,evento)))),
                        ('vendute',dict(vendute=39)),('acquisti',dict(acquisti=24)),('eccesso',dict(seconda=16)),
                        ('allarme',dict(allarme=True))]:
        prove.append(rileva(nome,lambda:verifica(**kwargs)))
    # Entrambe le nuove frazioni con troncamento dell'incremento sia in
    # acquisto sia in vendita. Le attese sono valori di riferimento espliciti.
    for q,tag,vendute,limite in [(.25,'quarto',20,11),(.75,'tre_quarti',60,35)]:
        ev=evento.copy()
        ev[0,9]=q
        tr=traccia.copy()
        tr[[0,2],5]=tr[[0,2],8]=tr[2,6]=81-vendute
        tr[[1,3],5]=tr[[1,3],8]=limite
        x=verifica(ev,tr,vendute,8,limite-8)
        assert x[tag]==1 and x['vincoli']==4 and sum(x[k] for k in a.QUOTE)==1
        for nome,lv,ac in [('vendita_eccessiva',vendute+1,limite-8),
                            ('acquisto_eccessivo',vendute,limite-7)]:
            prove.append(rileva(tag+'_'+nome,verifica,ev,tr,lv,8,ac))
        for i,delta,nome in [(0,-1,'vendita'),(1,1,'acquisto')]:
            err=tr.copy()
            err[[i,i+2],5]+=delta
            prove.append(rileva(tag+'_arrotondamento_'+nome,verifica,ev,err,vendute,8,limite-8))
        err=ev.copy()
        err[0,9]=q+.001
        prove.append(rileva(tag+'_fuori_griglia',verifica,err,tr,vendute,8,limite-8))
    # Volume realizzato mancante. Non può essere eseguita la vendita anche se la mediana è positiva.
    pm['vol'][31,0]=np.nan
    assert verifica(vendute=0,tr=traccia[:2])['ridotte_volumi']==1
    prove.append(rileva('volume_assente',verifica))
    assert len(set(prove))==len(prove)==50
    return dict(area=m,mesi=82,anomalie=len(prove),rilevate=len(prove),sfuggite=0)
if __name__=='__main__':
    rows=[collaudo(m) for m in ['TR','USA','EU']]
    v.scrivi(Path(__file__).with_name('collaudo.csv'),rows)
    print(rows)
