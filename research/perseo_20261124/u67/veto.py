"""Vincolo Top 2 del paniere locale. Un abbinamento richiede due cluster noti."""
import numpy as np


def scegli_coppia(ordine, punteggi, cluster):
    """Regola U46 per due posti, con graduatoria già ordinata e una riga per famiglia."""
    validi = [int(i) for i in ordine if cluster[i] >= 0 and np.isfinite(punteggi[i])]
    if len(validi) < 2:
        return (), "CASH_CLUSTER_INSUFFICIENTI"
    a, b = validi[:2]
    if cluster[a] != cluster[b]:
        return (a, b), "DUE_CLUSTER"
    for candidato in validi[2:12]:
        if cluster[candidato] != cluster[a] and punteggi[candidato] > 0:
            return (a, candidato), "SOSTITUITO_B"
    return (), "CASH_VETO"
