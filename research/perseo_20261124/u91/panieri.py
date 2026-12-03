"""Vincoli di universo degli ordini Perseo e sostituzione di una coppia già selezionata."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
from u67.veto import scegli_coppia
from u91.omologhi import HOMOLOGUES


class Panieri:
    def __init__(self):
        raw = pd.read_csv(HERE/'risultati/audit_cataloghi.csv.gz',keep_default_na=False)
        self.catalogs = {m:g.set_index('ticker',verify_integrity=True) for m,g in raw.groupby('market')}

    def universo(self, market):
        catalog = self.catalogs[market]
        return catalog[catalog.ammesso].copy()

    def verifica_ordini(self, market, acquisti, negoziabili=None):
        """Controllare tutte le gambe, riserva e rientri inclusi. Le vendite sono ammesse."""
        ids = set(acquisti)
        permitted = set(self.universo(market).index)
        if negoziabili is not None:
            permitted.intersection_update(negoziabili)
        wrong = sorted(ids-permitted)
        if wrong:
            raise ValueError(f'{market}, acquisti fuori paniere: {wrong}')

    def nuova_selezione(self, market, snapshot, day, negoziabili=None):
        """Graduatoria regionale per le nuove decisioni, con il veto storico U46."""
        if not snapshot.index.is_unique:
            raise ValueError('Serve un solo punteggio per strumento')
        names=self.universo(market).index.intersection(snapshot.index)
        if negoziabili is not None:
            names=names.intersection(negoziabili)
        local=snapshot.loc[names]
        good=local[local.eligible & local['rank'].notna() & local.score.notna() & local.cluster.ge(0)].copy()
        if good.known.isna().any() or (good.known>=pd.Timestamp(day)).any():
            raise ValueError('Snapshot non anteriore alla rotazione')
        good=good.sort_values('rank',kind='stable')
        if good['rank'].duplicated().any():
            raise ValueError('Rango non univoco nella graduatoria')
        good=good.drop_duplicates('family')
        ids,state=scegli_coppia(np.arange(len(good)),good.score.to_numpy(),good.cluster.to_numpy())
        selected=good.index[list(ids)].tolist()
        self.verifica_ordini(market,selected,negoziabili)
        return selected,state

    def coppia(self, market, sources, universe, day, negoziabili=None):
        """Snapshot locale indicizzato per ticker; i due slot condividono il veto di cluster.

        Coappartenenza: confrontare sorgente e candidato nella stessa partizione alla
        data del segnale. Un identificativo di cluster di un altro mese non è valido.
        """
        if len(sources) != 2 or not universe.index.is_unique:
            raise ValueError('Servono due slot e una sola riga per strumento')
        day = pd.Timestamp(day)
        available = self.universo(market)
        if negoziabili is not None:
            available = available.loc[available.index.intersection(negoziabili)]
        possible = universe[universe.eligible & universe['rank'].notna() & universe.cluster.ge(0)]
        possible = possible[possible.index.isin(available.index)]
        if possible.known.isna().any() or (possible.known >= day).any():
            raise ValueError('Graduatoria futura o senza data certa')
        catalog = self.catalogs[market]
        chosen = [None,None]
        notes = ['slot_vuoto','slot_vuoto']
        used_clusters, used_families = set(),set()

        def take(i,t,status):
            row=universe.loc[t]
            chosen[i]=t
            used_clusters.add(row.cluster)
            used_families.add(row.family)
            notes[i]=status

        # Prima riservare gli slot originari conformi. Così un rimpiazzo non
        # sottrae all'altra gamba una posizione legittima o il relativo cluster.
        for i,t in enumerate(sources):
            if t not in possible.index:
                continue
            row=possible.loc[t]
            if row.cluster not in used_clusters and row.family not in used_families:
                take(i,t,'confermato')
        for i,t in enumerate(sources):
            if chosen[i] is not None or not t:
                continue
            if t not in catalog.index or t not in universe.index or universe.at[t,'cluster']<0:
                notes[i]='cluster_origine_non_verificabile'
                continue
            known = universe.at[t,'known']
            if pd.isna(known) or known >= day:
                raise ValueError('Data del cluster di origine assente o futura')
            bucket=universe.at[t,'cluster']
            if bucket in used_clusters:
                notes[i]='veto_cluster_coppia'
                continue
            source=catalog.loc[t]
            approved=HOMOLOGUES[market].get(t,[])
            for alternative in approved:
                if alternative not in available.index or alternative not in universe.index:
                    continue
                alt=universe.loc[alternative]
                if not (alt.eligible and alt.cluster==bucket and alt.family not in used_families
                        and pd.notna(alt.known) and alt.known<day
                        and available.at[alternative,'macro']==source.macro):
                    continue
                take(i,alternative,'omologo_stesso_cluster')
                break
            if chosen[i] is not None:
                continue
            pool=possible[(possible.cluster==bucket) & ~possible.family.isin(used_families)]
            pool=pool[available.loc[pool.index,'macro'].eq(source.macro)]
            if source.gruppo and not source.gruppo.endswith('_UNRESOLVED'):
                pool=pool[available.loc[pool.index,'gruppo'].eq(source.gruppo)]
            if pool.empty:
                notes[i]='nessun_sostituto_compatibile'
                continue
            rank=pool['rank'].min()
            best=pool[pool['rank'].eq(rank)]
            if len(best)!=1:
                notes[i]='pareggio_senza_sostituto_univoco'
                continue
            take(i,best.index[0],'sostituito')
        self.verifica_ordini(market,[t for t in chosen if t],negoziabili)
        return chosen,notes
