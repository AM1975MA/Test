"""Verifica W20 indipendente. Eseguire python -B W20/revisore.py dalla radice
della replica completa W19 (input W17 e T123 W18 compresi).
Non usa il simulatore, i punteggi o le funzioni di scelta del calcolo W20.
"""
from pathlib import Path
import numpy as np
import pandas as pd

P = Path("W19/privato")
T = Path("W18/privato/esclusioni/W17/privato/T123")
AREE = ["TR", "USA", "EU"]
MODELLI = [r+"_"+s for r in ["R10","R01","R100","H"]
           for s in ["UNICA","E0013","E0414"]] + ["H_S11"]


def scadenze(g, area, t123=False):
    cartella = T if t123 else Path("W17/privato")/g
    scenario = "X123" if t123 else "B"
    path = P/("isolato" if t123 else "ris")/g/(area+"_"+scenario+".npz")
    with np.load(f"rebuild/senza/grid_{area}d2.npz") as grid:
        giorni = pd.DatetimeIndex(grid["dates"])
    mesi = np.flatnonzero(giorni.day.to_numpy() < np.roll(giorni.day.to_numpy(),1))
    mesi = np.unique(np.r_[0,mesi])
    data0 = giorni.searchsorted(pd.Timestamp("2022-04-01"))
    with np.load(P/"piani"/g/(area+"_"+scenario+".npz")) as f:
        h, fine, n = f["timing"].T
        assert np.all(n >= 12) and (h-fine).min() >= 5
        assert np.all(np.isin(f["I"],mesi+1)) and np.ptp(h-f["I"]) == 0
        assert np.all(np.isin(fine-21,mesi+1+(h-f["I"])[0]))
    with np.load(path) as a, np.load(cartella/(area+"_conti.npz")) as b:
        assert MODELLI == list(b["strategie"])
        tagli = a["cuts"]
        np.testing.assert_array_equal(tagli,mesi[47:81])
        np.testing.assert_array_equal(a["mo"],mesi[48:]-mesi[48])
        assert (mesi[48:82]-tagli).min() >= 5
        v = np.stack([b["interno_"+k] for k in MODELLI])
        assert v.shape == (13, tagli[-1]-data0+1)
        for k in MODELLI:
            assert b["ordini_"+k]["day"].max() < tagli[-1]
        scores = a["scores"]
        scelta = []
        for i,j in enumerate(tagli):
            passato = v[:,:1+j-data0]
            ratio = (passato/np.maximum.accumulate(passato,axis=1)).min(axis=1)
            punti = np.log(passato[:,-1]/10000*np.minimum(1,ratio/ratio[0]))
            np.testing.assert_allclose(punti,scores[i,2],atol=1e-12,rtol=0)
            scelta.append(next(k for k,y in enumerate(punti) if y >= max(punti)-1e-12))
        np.testing.assert_array_equal(scelta,a["ch"][0])
    return np.array(scelta), mesi, (h-fine).min(), (mesi[48:82]-tagli).min()


def dati_tr():
    g = {}
    with np.load("rebuild/senza/grid_TRd2.npz") as f:
        for k in "dates tickers dist bm uneg ud1 gap recovery cooldown_rule".split():
            g[k] = f[k]
        adj = np.where(f["low_observed"],f["C"],np.nan)
    with np.load("conto_TR/assi.npz") as f:
        np.testing.assert_array_equal(f["dates"],g["dates"])
        np.testing.assert_array_equal(f["names"],g["tickers"][:-2])
    with np.load("conto_TR/barre.npz") as f:
        raw = f["raw"]
        g["prec"] = f["pc"]
    op,lo,cl,div = (raw[:,:,i] for i in [0,1,3,5])
    g["ok"] = (op>0)&np.isfinite(op)&np.isfinite(g["prec"])&(g["prec"]>0)
    g["prezzo"] = pd.DataFrame(op).where(g["ok"]).ffill().fillna(1).to_numpy()
    g["lo"] = lo
    g["div"] = np.nan_to_num(div)
    rel = adj[2:]/adj[:-2]
    bm = list(g["tickers"]).index(g["bm"].item())
    # Il segnale indicizzato dall'apertura t usa al più la chiusura t-1.
    g["rientro"] = np.full_like(op,np.nan)
    forte = (adj[2:]>adj[1:-1]) & (rel>rel[:,bm,None])
    g["rientro"][3:] = np.where(forte[:-1,:-2],cl[2:-1],np.nan)
    return g


def saldo(g,ordini,inizio,fine):
    # Verifica di cassa e posizioni indipendente dai bersagli e dal motore di stop.
    saldo = np.zeros(fine-inizio+1)
    assert (ordini['day']>=inizio).all() and (ordini['day']<fine).all()
    np.testing.assert_allclose(ordini["fee"],1+np.abs(ordini["qty"]*ordini["price"])*.0015)
    np.add.at(saldo,ordini["day"]-inizio+1,-ordini["qty"]*ordini["price"]-ordini["fee"])
    saldo = 10000+saldo.cumsum()
    assert saldo.min()>=0
    for j in np.unique(ordini["id"]):
        righe = ordini[ordini["id"]==j]
        pos = np.zeros(len(saldo))
        np.add.at(pos,righe["day"]-inizio+1,righe["qty"])
        pos = pos.cumsum()
        assert (pos>=0).all()
        saldo += pos*g["prezzo"][inizio:fine+1,j]
        saldo += (pos*g["div"][inizio:fine+1,j]).cumsum()
    return saldo


def rifai(g,lib,indice,inizio,fine):
    # Riscrittura della gestione giornaliera di W10 per il solo caso base TR.
    # Il conto parte una sola volta. Stop, rientri, cassa e dividendi attraversano i mesi.
    cassa = 10000.
    cedole = 0.
    pos,attese = {},{}
    ultimo = None
    pausa = 0
    nav,ordini = [],[]
    def muovi(j,q,px,stop):
        nonlocal cassa
        if q:
            fee = 1+abs(q*px)*.0015
            cassa -= q*px+fee
            pos[j]=pos.get(j,0)+q
            if pos[j]==0:
                del pos[j]
            ordini.append((t,j,q,px,fee,int(stop)))
    for t in range(inizio,fine+1):
        cedole+=sum(q*g["div"][t,j] for j,q in pos.items())
        op = g["prezzo"][t]
        patrimonio = cassa+sum(q*op[j] for j,q in pos.items())
        nav.append(patrimonio+cedole)
        if t==fine:
            break
        k = indice[t]
        nomi,pesi,modo,freno,massimo,shock = (a[k,t] for a in lib)
        piano = {}
        for j,x in zip(nomi,pesi):
            if x>0 and j<len(op):
                piano[j]=piano.get(j,0)+x
        cuscino=max(0.,1-sum(piano.values()))
        rischio = sum(g["gap"][t-1,j]*x for j,x in piano.items())
        allarme = shock and ((g["ud1"][t-1]>=.70 and rischio<=-.032) or
                            (g["uneg"][t-1]>=.75 and rischio<=-.044))
        regola = g["cooldown_rule"][t]
        if allarme:
            quota,pausa = .25,3
        else:
            if regola==1 and g["recovery"][t]:
                pausa=0
            quota=1. if not pausa else (1-.25*pausa if regola==2 else .25)
            pausa=max(0,pausa-1)
        quota=min(quota,massimo)
        assenti = set()
        for j in piano.keys() & attese.keys():
            da,a,livello=attese[j]
            if t>=a or (g["rientro"][da:t+1,j]>=livello).any():
                del attese[j]
            else:
                assenti.add(j)
        if assenti:
            piano={j:x for j,x in piano.items() if j not in assenti}
            residuo=cuscino+sum(piano.values())
            if residuo:
                piano={j:x/residuo for j,x in piano.items()}
                cuscino/=residuo
            quota*=residuo
        varia = ultimo is None
        if not varia:
            prec,s,r = ultimo
            varia = max([abs(quota-s),abs(cuscino-r)]+[abs(prec.get(j,0)-piano.get(j,0)) for j in prec.keys()|piano.keys()])>1e-12
        partecipanti = pos.keys()|{j for j in piano if quota>0}
        if varia and all(g["ok"][t,j] for j in partecipanti):
            variazioni = {j:int(.95*patrimonio*(piano.get(j,0)*quota)/op[j])-pos.get(j,0)
                          for j in sorted(pos.keys()|piano.keys())}
            for j in sorted(variazioni,key=lambda z:variazioni[z]>0):
                muovi(j,variazioni[j],op[j],False)
            ultimo=piano,quota,cuscino
        for j in sorted(pos):
            if not g["ok"][t,j]:
                continue
            pc = g["prec"][t,j]
            barriera=pc*(1-(g["dist"][t,j] if freno else .055))
            if op[j]<=barriera or 0<g["lo"][t,j]<=barriera:
                base=min(barriera,op[j])
                muovi(j,-pos[j],base*.999,True)
                severo = base<=.92*pc
                attese[j]=(t+(4 if severo else 2),t+(7 if severo else 4),(base+pc)/2)
                if not modo:
                    pausa=3
                ultimo=None
    return np.array(nav),np.array(ordini,dtype=[('day','<u2'),('id','<u2'),('qty','<f8'),
                                              ('price','<f8'),('fee','<f8'),('stop','u1')])


def verifica():
    assert __debug__
    gaps = []
    for area in AREE:
        for g in ["FULL"]+[f"{j:02}{a}" for j in range(1,16) for a in "AB"]:
            gaps.append(scadenze(g,area)[2:])
    scelta,mesi,ridge,conto = scadenze("FULL","TR",True)
    gaps.append((ridge,conto))
    print("W20 | Riscontro separato di calendari e selettore W11, da input W17–W19")
    print(f"{len(gaps)} pannelli inclusa la diagnosi T123, {len(gaps)*34} scelte riprodotte, "
          f"anticipo minimo in sedute per esiti Ridge {min(x[0] for x in gaps)}, per tagli conto {min(x[1] for x in gaps)}.")
    g = dati_tr()
    giorni = pd.DatetimeIndex(g["dates"])
    date = mesi[48:]
    primo,ultimo = date[0],date[-1]
    anni = (giorni[ultimo]-giorni[primo]).days/365.2425
    with np.load(P/"ris/FULL/TR_X123.npz") as f, np.load(P/"isolato/FULL/TR_X123.npz") as t:
        # Il solo S11 cambia tra X123 simultaneo e T123 isolato. Mai scelto da G isolato.
        assert not (scelta==12).any()
        assert np.count_nonzero(scelta!=f["ch"][0])==3
        lib = [f["target_"+k] for k in ["ids","w","mode","br","cap","shock"]]
        capitale,ordini = t["G"],t["G_ord"]
        minimo = []
        def sim(s,stop):
            ind = np.full(len(giorni),-1)
            for i,k in enumerate(s):
                ind[date[i]:date[i+1]]=k
            assert np.all(ind[primo:stop]>=0)
            return rifai(g,lib,ind,primo,stop)
        errori = []
        for k,nome in enumerate(MODELLI):
            z = t if nome=="H_S11" else f
            nav,ord = z[nome],z[nome+"_ord"]
            errori.append(abs(nav-saldo(g,ord,primo,ultimo)).max())
            if k!=12:
                v,b=rifai(g,lib,np.full(len(giorni),k),primo,ultimo)
                np.testing.assert_array_equal(b,ord)
                np.testing.assert_allclose(v,nav,rtol=0,atol=1e-8)
            minimo.append(100*((nav[-1]/10000)**(1/anni)-1))
    assert max(errori)<1e-7 and min(minimo)>0
    v,b=sim(scelta,ultimo)
    np.testing.assert_array_equal(b,ordini)
    np.testing.assert_allclose(v,capitale,rtol=0,atol=1e-8)
    print(f"T123 isolato. Verificati 13 saldi giornalieri dai movimenti, errore massimo {max(errori):.2e} EUR."
          f" CAGR dal {min(minimo):.4f}% al {max(minimo):.4f}%.")
    print(f"Simulatore riscritto per TR. Identici tutti gli ordini dei 12 singoli senza S11 e di G ({len(b)} ordini, saldo {v[-1]:.2f} EUR). "
          "Per S11 solo verifica contabile. Altri mercati invariati, tre scelte diverse dallo stress simultaneo.")
    print("mese     precedente  nuovo        G_pct  resta_pct  G_meno_resta_pp")
    scarti=[]
    for i in np.flatnonzero(scelta[1:]!=scelta[:-1])+1:
        s=scelta.copy()
        s[i]=s[i-1]
        alt,ops=sim(s,date[i+1])
        np.testing.assert_array_equal(ops[ops["day"]<date[i]],b[b["day"]<date[i]])
        j=date[i]-primo
        np.testing.assert_allclose(alt[:j+1],v[:j+1],rtol=0,atol=1e-8)
        now=100*(v[date[i+1]-primo]/v[j]-1)
        old=100*(alt[-1]/v[j]-1)
        scarti.append(now-old)
        print(f"{giorni[date[i]]:%Y-%m}  {MODELLI[s[i]]:11} {MODELLI[scelta[i]]:11} {now:7.3f} {old:10.3f} {now-old:15.3f}")
    r,_=sim(np.r_[scelta[0],scelta[:-1]],ultimo)
    print(f"Cambio favorevole {sum(x>0 for x in scarti)}/{len(scarti)}. Scarti locali non sommabili. "
          f"Rinvio continuo di un mese, saldo {r[-1]:.2f} EUR e CAGR {100*((r[-1]/10000)**(1/anni)-1):.4f}%.")
    print("Il controfattuale ritarda la scelta del modello. Ogni modello continua ad aggiornare i titoli.")
    print("Controllo condizionato ai bersagli e ai segnali W19. L'ingresso degli ordini usa la stessa apertura per dimensionare ed eseguire.")
    print("La verifica non certifica l'origine storica dei punteggi, le intestazioni del catalogo, la liquidità o la disponibilità reale dei prezzi.")
    print("Le tre esclusioni individuate a posteriori servono a diagnosticare un caso noto.")

if __name__=="__main__":
    verifica()
