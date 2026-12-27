"""Verifica W20 D in sola lettura. Eseguire python -B W20/verificaD.py
dalla radice di replica con W19 completo e matrici esterne W20.
La formazione e i pesi di ogni gruppo sono ricostruiti direttamente da W19.
"""
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path
import numpy as np
import pandas as pd

P = Path("W19/privato")
Q = Path("W20/privato")
TOL = 1e-12


def controlla(area, gruppo, date, piani, cassa, filtro):
    codice = f"{area}_B.npz"
    with np.load(P/"piani"/gruppo/codice) as file:
        ir = file["I"]
        rr = file["pair"]
        hs = file["D"][0,:,:2].astype(int)
        hn = file["NO_CLUSTER"][0,:,:2].astype(int)
        cron = file["timing"]
        assert np.all(cron[:,0]-cron[:,1] >= 5)
    assert len(piani)==len(hs)==len(hn)
    assert np.all(np.diff(ir)>0) and np.all(np.diff(piani)>0)
    with np.load(P/"ris"/gruppo/codice) as file:
        nomi = file["target_ids"]
        quote = file["target_w"]
    with np.load(Q/f"{gruppo}_{area}.npz") as file:
        start = int(file["start"])
        np.testing.assert_array_equal(date[start:].values,file["dates"])
        attesi, pesi = file["D_ids"],file["D_w"]
    assert attesi.shape == pesi.shape == (len(date)-1-start,2)
    assert date[start] == date[date.searchsorted(pd.Timestamp("2024-01-01"))]
    assert date[-1] == pd.Timestamp("2026-11-02")
    conto=Counter(universi=1)
    errore=0.
    # Si avanza lungo le sedute del mercato. Non si carica mai un piano futuro.
    r=h=-1
    for t in range(start,len(date)-1):
        cambio=False
        while r+1<len(ir) and ir[r+1]<=t:
            r+=1
            cambio=True
        while h+1<len(piani) and piani[h+1]<=t:
            h+=1
            cambio=True
        assert min(r,h)>=0
        if cambio:
            coppie=[tuple(sorted(a)) for a in rr[r] for _ in range(3)]
            coppie += [tuple(sorted(hs[h]))]*3+[tuple(sorted(hn[h]))]
            assert len(coppie)==13
            assert np.r_[filtro,True,True][np.array(coppie)].all()
            cnt=Counter(coppie)
            fattori=[1/(len(cnt)*cnt[c]) for c in coppie]
            assert abs(fsum(fattori)-1)<TOL
        voti=defaultdict(list)
        for k, coeff in enumerate(fattori):
            for j,w in zip(nomi[k,t],quote[k,t]):
                if j<cassa and w>0:
                    assert j in coppie[k] and filtro[j]
                    voti[j].append(w*coeff)
        domanda={j:fsum(w) for j,w in voti.items()}
        budget=fsum(domanda.values())
        assert 0<=budget<=1+TOL
        ordine=sorted(domanda,key=lambda j:(-domanda[j],j))
        a=attesi[t-start]
        w=pesi[t-start]
        # Le posizioni prive di budget sono marcate con l'indice della cassa.
        assert np.all((w>0)==(a<cassa)) and np.all(a[w==0]==cassa)
        ricevuti=list(a[w>0])
        assert len(set(ricevuti))==len(ricevuti)==min(2,len(ordine))
        for j,k in zip(ricevuti,ordine):
            assert abs(domanda[j]-domanda[k]) <= TOL
        if len(ordine)>1:
            secondo=domanda[ordine[1]]
            pari=[j for j in ordine if abs(domanda[j]-secondo)<=TOL]
            conto["primi_pari"]+=int(ordine[0] in pari)
            conto["tre_pari"]+=int(len(pari)>=3)
            if len(ordine)>2 and ordine[2] in pari:
                conto["soglia"]+=1
                # Spareggio lessicografico per ID numerico con tolleranza.
                altri=[j for j in ordine if domanda[j]>secondo+TOL]
                standard=(altri+sorted(pari))[:2]
                conto["scelta_numerica_diversa"]+=int(set(ricevuti)!=set(standard))
                if gruppo=="FULL":
                    conto["soglia_full"]+=1
                    conto["diversa_full"]+=int(set(ricevuti)!=set(standard))
            elif set(ricevuti)!=set(ordine[:2]):
                raise AssertionError((area,gruppo,t))
            conto["ordine_inverso"]+=int(set(ricevuti)==set(ordine[:2]) and ricevuti!=ordine[:2])
        massa=fsum(domanda[j] for j in ricevuti)
        ricostruzione=[budget*domanda[j]/massa if j in domanda else 0 for j in a]
        errore=max(errore,abs(fsum(w)-budget),max(abs(x-y) for x,y in zip(w,ricostruzione)))
        assert errore<TOL
        conto["sedute"]+=1
        conto["unica"]+=int(len(cnt)==1)
        conto["zero"]+=int(budget==0)
    return conto,errore


def main():
    assert __debug__
    storia=pd.read_csv("D2/et12/dati/piani.csv")
    gruppi=["FULL"]+[f"{j:02}{a}" for j in range(1,16) for a in "AB"]
    totale=Counter()
    err=0.
    print("W20 D | Ricostruzione indipendente delle proposte e dei bersagli su W19")
    print("Zona  conti  sedute  una_coppia  cassa  primi_pari  soglia_2_3  soglia_full  almeno_tre_pari  diversa_da_ID  diversa_full  ordine_inverso")
    with np.load(P/"universi.npz") as pool:
        for area in ("TR","USA","EU"):
            with np.load(f"rebuild/senza/grid_{area}d2.npz") as file:
                giorni=pd.DatetimeIndex(file["dates"])
                cassa=len(file["tickers"])-2
            s=storia[(storia.market==area)&(storia.date<'2026-11-02')]
            assert (s.known<s.date).all() and (s.prior.fillna("")<s.date).all()
            piani=giorni.get_indexer(pd.to_datetime(s.date))
            assert np.all(piani>=0)
            conta=Counter()
            for g in gruppi:
                cc,e=controlla(area,g,giorni,piani,cassa,pool[f"{g}_{area}_B"])
                conta.update(cc)
                err=max(err,e)
            totale.update(conta)
            mostra(area,conta)
    mostra("Tot",totale)
    print(f"Scarto massimo sui pesi e sul budget {err:.3g}. Tolleranza {TOL:.0e}.")
    print("Il denominatore è costituito da sedute per conto, non da eventi indipendenti. T123 escluso.")
    print("Primi pari indica un pareggio fra primo e secondo. Soglia 2–3 indica che più nomi possono occupare il secondo posto.")
    print("Le colonne full si riferiscono ai soli cataloghi interi. Almeno tre pari richiede tre o più nomi allo stesso livello del secondo.")
    print("Diversa da ID misura una coppia diversa applicando l'indice numerico minore agli ex aequo entro tolleranza.")
    print("Ordine inverso indica stessi due titoli con ordine diverso dal calcolo con somma compensata.")
    print("I piani, i bersagli dopo le uscite e le date di disponibilità sono quelli di W19, senza certificazione delle fonti a monte.")


def mostra(area,c):
    colonne="universi sedute unica zero primi_pari soglia soglia_full tre_pari scelta_numerica_diversa diversa_full ordine_inverso"
    print(area,*(c[k] for k in colonne.split()))


if __name__=="__main__":
    main()
