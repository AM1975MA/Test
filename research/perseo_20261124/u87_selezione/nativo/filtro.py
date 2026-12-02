"""Confronto di due ordini preventivi dallo stesso stato, alla chiusura nota."""
import numpy as np
from action_engine import BranchRecovery, apply_position, clone_recovery
from fork import recover_snapshot, snapshot, subperiod


class PianoFisso:
    def __init__(self, pesi):
        self.pesi = pesi

    def before(self, k, target, held):
        return self.pesi.copy()


def preventivo(engine, bank, k, held, pesi):
    # Tre righe per il motore nativo: la precedente per i segnali ritardati,
    # la centrale per l'ordine pro forma e una riga terminale senza negoziazione.
    left = k - 1
    state = subperiod(bank["q"], left, k + 2)
    precedente = state["PC"][1].copy()
    for chiave in ("O", "C", "L", "PC"):
        state[chiave] = state[chiave].copy()
        state[chiave][1:] = precedente
    for chiave in ("observed", "low_observed"):
        if chiave in state:
            state[chiave] = state[chiave].copy()
            state[chiave][1:] = state[chiave][0]
    for chiave in ("UH", "SA", "gap", "ud1", "uneg"):
        state[chiave] = state[chiave].copy()
        state[chiave][1:] = 0
    state.update(_action_resume=recover_snapshot(snapshot(held), left),
                 _reentry_controller=BranchRecovery(clone_recovery(held["controller"]), left),
                 _decision_observer=PianoFisso(pesi))
    kwargs = dict(bank["kwargs"], event_log=None, order_log=None, broker_log=None,
                  alarm_log=None, fast_stop=False, ordinary_alarm=False, selection_hook=None)
    assert kwargs["exposure_timing"] == "PREVIOUS"
    result = engine(state, bank["events"][left:k+2], **kwargs)
    ledger = result["ledger"]
    return dict(posizioni=result["primary_units"][1] * precedente,
                nav=ledger[1,0], costo=ledger[1,5], rinviato=bool(ledger[1,11]))


class ScelteMensili:
    def __init__(self, tape, dates, names, scelte, modo, engine, bank):
        self.tape = tape
        self.names = {str(n): j for j,n in enumerate(names)}
        self.scelte = {dates.get_loc(r.date):r for r in scelte.itertuples() if r.date in dates[:-1]}
        self.dates = dates
        self.modo = modo
        self.engine = engine
        self.bank = bank
        self.azione = None
        self.log = []

    def before(self, k, target, held):
        originale = self.tape[k].copy()
        if k == 0 or self.dates[k].month != self.dates[k-1].month or self.dates[k].year != self.dates[k-1].year:
            self.azione = None
        r = self.scelte.get(k)
        if r is not None and isinstance(r.proposal, str) and isinstance(r.b, str):
            a, b, nuovo = [self.names[x] for x in (r.a,r.b,r.proposal)]
            assert originale[a] > 1e-12 and originale[b] > 1e-12 and originale[nuovo] < 1e-12
            congelata = r.selected == r.proposal
            if self.modo == "FISSO":
                if congelata:
                    assert r.date == r.executed
                attiva = congelata
            else:
                opzione = apply_position(originale,b,nuovo,1.)
                tieni = preventivo(self.engine,self.bank,k,held,originale)
                cambia = preventivo(self.engine,self.bank,k,held,opzione)
                assert abs(tieni["nav"] - cambia["nav"]) < 1e-12
                trasferibile = max(0.,min(tieni["posizioni"][b] - cambia["posizioni"][b],
                                           cambia["posizioni"][nuovo] - tieni["posizioni"][nuovo]))
                incremento = max(cambia["costo"]-tieni["costo"],0.)
                valore = r.predicted * trasferibile
                quotabile = not (cambia["rinviato"] or tieni["rinviato"])
                attiva = quotabile and valore > incremento
                # Il ledger è normalizzato al capitale iniziale nativo di 10.000.
                self.log.append(dict(date=r.date,a=r.a,b=r.b,proposal=r.proposal,predicted=r.predicted,
                                     transferable=10000*trasferibile,estimated_value=10000*valore,
                                     incremental_fee=10000*incremento, quotable=quotabile,
                                     frozen=congelata, native=attiva))
            if attiva:
                self.azione = b, nuovo
        if self.azione is None:
            return originale
        return apply_position(originale,*self.azione,1.)
