"""Strato opzionale tra gli obiettivi BP e il conto. Nessuna chiamata a intermediari.
La prima chiamata corrisponde alla prima seduta della simulazione interna.
Inizializzare con i pesi pieni BP della seduta immediatamente precedente.
Una istanza per paniere, una chiamata prima di ogni apertura locale.
"""
from datetime import date
import numpy as np

class Diretta:
    def __init__(self, precedente):
        """precedente = dizionario {identificativo: peso}, senza linee di liquidità."""
        self.pesi={k:v for k,v in precedente.items() if v>0}
        self.giorno=None
        self.coppia=None

    def passo(self, giorno, coppia, pesi_bp, tetto_bp, log_chiusure):
        """giorno è una data ISO. coppia e pesi_bp hanno due elementi ordinati.
        log_chiusure associa ogni identificativo ammesso alle ultime 22 chiusure
        logaritmiche, in ordine crescente, concluse ieri. Usare NaN per le mancanze.
        Un posto senza posizione può essere None e deve avere peso nullo.
        Gli ordini, gli altri vincoli e le distanze iniziali dello stop spettano a BP.
        """
        t=date.fromisoformat(giorno)
        if self.giorno is not None and t<=self.giorno:raise ValueError('Attesa una seduta successiva')
        if len(pesi_bp)!=2 or len(coppia)!=2 or not (0<=tetto_bp<=1):raise ValueError('Controllare obiettivi BP')
        coppia=tuple(coppia)
        x=np.array(pesi_bp,dtype=float)
        if not (np.all(x>=0) and x.sum()<=1+1e-10):raise ValueError('Pesi non validi')
        nomi=[k for k,w in zip(coppia,x) if w>0]
        if len(nomi)!=len(set(nomi)) or any(k not in log_chiusure for k in nomi):raise ValueError('Posizioni duplicate o fuori paniere')
        arr=np.array(list(log_chiusure.values()),float)
        if arr.ndim!=2 or arr.shape[1]!=22:raise ValueError('Occorrono le 22 chiusure precedenti')
        mov=arr[:,-1]-arr[:,-6]
        valid=mov[np.isfinite(mov)]
        debole=len(valid)>0 and np.mean(valid>0)<.40
        if self.coppia!=coppia or self.giorno is None or t.isocalendar()[:2]!=self.giorno.isocalendar()[:2]:
            r=np.zeros(21)
            for nome,w in zip(coppia,x):
                if w>0:
                    r+=np.expm1(np.diff(log_chiusure[nome]))*(w/x.sum())
            ok=r[np.isfinite(r)]
            self.coda=self.recup=False
            if len(ok)>=14:
                semi=np.sqrt(252*np.mean(np.minimum(ok,0)**2))
                self.coda=bool(semi>.20 and (debole or np.log1p(r[-5:]).sum()<0))
                self.recup=bool(np.std(ok,ddof=1)*np.sqrt(252)>.30 and np.log1p(ok).sum()>0)
        pieno={k:w for k,w in zip(coppia,x) if w>0}
        if self.giorno is not None and pieno.keys()==self.pesi.keys() and abs(sum(self.pesi.values())-sum(pieno.values()))<=1.e-10:
            pieno=self.pesi.copy()
        gradi=False
        obiettivo=pieno.copy()
        for k,w in pieno.items():
            ieri=self.pesi.get(k,0.)
            a=log_chiusure[k]
            if w>ieri and (debole or a[-1]<a[-6]):
                obiettivo[k]=ieri+.5*(w-ieri)
                gradi|=w>ieri+1e-10
        fermo=any(abs(pieno.get(k,0)-w)>1e-10 for k,w in zip(coppia,x))
        self.giorno=t;self.coppia=coppia;self.pesi=pieno
        tetto=min(.80,tetto_bp) if self.coda else tetto_bp
        return dict(pesi=[obiettivo.get(k,0.) for k in coppia],tetto=tetto,
            moltiplicatore_stop=.85 if self.recup else 1.,scarto_rientro=-int(self.recup),
            azioni=[tetto+1.e-12<tetto_bp,self.recup,bool(gradi),fermo])
