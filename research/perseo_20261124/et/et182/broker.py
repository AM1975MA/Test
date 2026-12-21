"""Esecuzione D2 ET180 con dati precaricati. Linux, g++, NumPy e ctypes."""
import ctypes as ct
from functools import lru_cache
import os
from pathlib import Path
import subprocess
from typing import NamedTuple

import numpy as np


class Fill(NamedTuple):
    """Indice di seduta da zero, ticker, prezzo, quantità firmata, costo, tipo."""
    day: int
    ticker: str
    price: float
    quantity: float  # acquisto positivo, vendita negativa
    cost: float      # ticket + impatto, in valuta del conto
    kind: str        # REBALANCE o STOP


_QUOTE = np.dtype([('open', 'f8'), ('low', 'f8'), ('pc', 'f8'), ('observed', 'u1')],
                  align=True)


class _Market(ct.Structure):
    _fields_ = [('days', ct.c_int), ('n', ct.c_int)] + [
        (name, ct.c_void_p) for name in
        'quotes gap confirmation ud1 uneg mode cooldown recovery'.split()
    ]


class _Fill(ct.Structure):
    _fields_ = [('day', ct.c_int), ('id', ct.c_int), ('price', ct.c_double),
                ('quantity', ct.c_double), ('fee', ct.c_double), ('stop', ct.c_int)]


@lru_cache(maxsize=1)
def _load():
    # Una sola compilazione per processo, senza .so persistenti né file condivisi.
    src = Path(__file__).resolve().with_suffix('.cpp')
    fd = os.memfd_create('broker-d2')
    try:
        path = f'/proc/self/fd/{fd}'
        subprocess.run(['g++', '-std=c++17', '-O3', '-ffp-contract=off', '-pipe',
                        '-fPIC', '-shared', str(src), '-o', path],
                       check=True, pass_fds=(fd,), env=dict(os.environ, TMPDIR=str(src.parent)))
        run = ct.CDLL(path).run_d2
    finally:
        os.close(fd)
    p, i, s = ct.c_void_p, ct.c_int, ct.c_int64
    run.argtypes = [ct.POINTER(_Market), p, p, p, s, s, i, i, p, i, i, i, p, p, ct.POINTER(_Fill)]
    run.restype = i
    return run


def _array(x, shape, dtype, name):
    a = np.asarray(x, dtype=dtype, order='C')
    if not a.flags.aligned:
        a = a.copy()
    if a.shape != shape:
        raise ValueError(f'{name} richiede forma {shape}, ricevuta {a.shape}')
    return a


_SCENARIOS = {'base': 0, 'cost': 1, 'lag': 2, 'joint': 3}
_ERRORS = ('', 'NAV non positivo', 'cap non valido', 'indici o pesi non validi',
           'budget non riconciliato', 'prezzo non valido', 'distanza stop non valida')


class Broker:
    """Un'istanza per mercato. Lasciare inalterati i dati di q dopo il caricamento."""

    def __init__(self, q, bm):
        opening = q['O']
        D, N = self.shape = np.shape(opening)
        self.tickers = tuple(map(str, q['tickers']))
        if D < 1 or N < 3 or D*N >= 2**31 or len(self.tickers) != N:
            raise ValueError('Dimensioni D2 non valide')
        benchmark = self.tickers.index(bm)
        if 'alt' in q and np.any(np.asarray(q['alt']) >= 0):
            raise ValueError('ET180 richiede alt=-1')

        def matrix(name, dtype=np.float64):
            return _array(q[name], self.shape, dtype, name)

        def daily(name, dtype=np.float64):
            return _array(q.get(name, np.zeros(D, dtype)), (D,), dtype, name)

        op = _array(opening, self.shape, np.float64, 'O')
        gap = matrix('gap')
        if not (np.all(op[:, -2:] == 1) and np.all(gap[:, -2:] == 0)):
            raise ValueError('Attesi due cash sintetici finali a prezzo 1 e gap nullo')
        obs = matrix('observed', np.bool_) if 'observed' in q else np.ones(self.shape, bool)
        lobs = matrix('low_observed', np.bool_) if 'low_observed' in q else obs
        quotes = np.empty(self.shape, dtype=_QUOTE)
        quotes['open'] = op
        quotes['pc'] = matrix('PC')
        quotes['low'] = matrix('L')
        quotes['low'][~lobs] = np.nan
        quotes['observed'] = obs
        del op, opening, obs
        close = matrix('C')
        close = np.where(lobs & np.isfinite(close) & (close > 0), close, np.nan)
        # Due dei tre criteri SHOCK_DEPTH non dipendono né dal piano né dallo stop.
        # Conserva la chiusura solo se in rialzo e più forte del benchmark.
        relative = close[2:] / close[:-2]
        valid = ((close[2:] > close[1:-1]) &
                 (relative > relative[:, benchmark, None]))
        close[2:][~valid] = np.nan
        close[:2] = np.nan
        mode, cooldown = daily('risk_mode', np.uint8), daily('cooldown_rule', np.uint8)
        if np.any(mode > 1) or np.any(cooldown > 2):
            raise ValueError('Policy non D2')
        self._events = daily('events', np.bool_)
        # Mantiene vivi tutti i buffer di cui il C++ riceve l'indirizzo.
        self._buffers = (quotes, gap, close, daily('ud1'), daily('uneg'),
                         mode, cooldown, daily('recovery', np.bool_))
        self._market = _Market(D, N, *(a.ctypes.data for a in self._buffers))
        self._run = _load()

    def run(self, ids, w, dist, g, sc='base', reentry=True, shock=True,
            events=None, details=False):
        """Riparte da 10.000. ids e w sono [D,2], cap g ed eventi [D].

        I pesi dei due cash e la quota residua confluiscono nel cash A.
        dist[D,N] usa gli indici globali. dist[D,2] segue gli slot quotidiani.
        In caso di cambio bloccato, lo stop di un titolo rimasto fuori coppia
        usa il 5,5% in formato compatto. Per altre soglie usare dist[D,N].
        Con IMMEDIATE gli eventi aggiornano solo il flag interno di refresh
        di ET28, senza forzare ordini o modificare le serie restituite.
        reentry=False consente il rientro a k+4, shock=False disattiva solo
        la riduzione sistemica, lasciando attivi cap e cooldown da stop.

        nav precede gli ordini. exposure è ledger[:,12] (cash del piano incluso),
        reentry conta i riacquisti dopo stop. L'ultima apertura ha solo il NAV.
        details aggiunge fills, lista cronologica di Fill in valuta del conto.
        """
        D, N = self.shape
        if sc not in _SCENARIOS:
            raise ValueError(f'Scenario non previsto: {sc}')
        # L'unico consumatore di events in ET28 è ledger[:,19] (refresh).
        # Con IMMEDIATE serve solo convalidare l'allineamento del calendario.
        events = self._events if events is None else _array(events, (D,), np.bool_, 'events')
        ids = np.asarray(ids)
        if ids.dtype.kind not in 'iu':
            raise TypeError('ids richiede indici interi')
        ids = _array(ids, (D, 2), np.int64, 'ids')
        w = _array(w, (D, 2), np.float64, 'w')
        g = _array(g, (D,), np.float64, 'g')
        dist = np.asarray(dist)
        if dist.shape not in ((D, 2), (D, N)):
            raise ValueError('dist richiede forma [D,2] o [D,N]')
        # Anche una vista non contigua della matrice completa passa senza copia.
        if dist.dtype not in (np.float64, np.float32) or not dist.flags.aligned:
            dist = np.require(dist, dtype=np.float64, requirements=['A'])
        rs, cs = (stride // dist.itemsize for stride in dist.strides)
        data = np.zeros((4, D))
        counts = np.zeros((3, D), dtype=np.int32)
        # Due vendite, due acquisti, fino a due stop nella stessa seduta.
        fills = (_Fill * (6*D))() if details else None
        n = self._run(self._market, ids.ctypes.data, w.ctypes.data, dist.ctypes.data,
                      rs, cs, dist.shape[1] == 2, dist.itemsize == 4, g.ctypes.data,
                      _SCENARIOS[sc], bool(reentry), bool(shock),
                      data.ctypes.data, counts.ctypes.data, fills)
        if n < 0:
            k, code = divmod(-n, 10)
            raise ValueError(f'Seduta {k}: {_ERRORS[code]}')
        result = dict(nav=data[0], fees=data[1], turnover=data[2], exposure=data[3],
                      orders=counts[0], stops=counts[1], reentry=counts[2])
        if details:
            result['fills'] = [Fill(f.day, self.tickers[f.id], f.price, f.quantity,
                                    f.fee, 'STOP' if f.stop else 'REBALANCE')
                               for f in fills[:n]]
        return result
