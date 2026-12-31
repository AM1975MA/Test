"""Riscontro indipendente delle correlazioni, del calendario e degli aggregati."""
import numpy as np
import pandas as pd
from diagnosi import rho, pair, OUT

rng = np.random.default_rng(133)
z = rng.normal(size=60)
x = rng.normal(size=(60,4)) + z[:,None]
Z = np.c_[np.ones(60), z]
res = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
np.testing.assert_allclose(rho(x[:,0], x[:,1:], z), np.corrcoef(res.T)[0,1:], atol=1e-12)

# Gli input ipotetici successivi non cambiano la diagnosi, lista fissa.
h, n = 80, 60
o = np.exp(.01*np.cumsum(rng.normal(size=(110,n)),axis=0))
e = dict(op=o, ok=np.ones_like(o, bool), bm=0, med=np.ones_like(o),
         vol=rng.uniform(1,100,size=o.shape))
args = (h, 1, 2, 3, np.arange(2,n), e, np.arange(n))
before = pair(*args)
assert "ampiezza" in before
e["op"][h:] *= 10
e["vol"][h:] = -1
e["med"][h+1:] = 0  # med[h] è calcolata sui volumi fino a h-1
e["ok"][h:] = False
assert before == pair(*args)

df = pd.read_csv(OUT/"aggregati.csv")
ct = pd.read_csv(OUT/"confronto.csv")
for m in ("TR","USA"):
    for method in ("lontana","vicina"):
        t = df[(df.mercato == m) & (df.confronto == method)].set_index("metrica")
        def k(metric):
            return t.loc[metric,"totale"]
        assert k("ampie_attive") + k("forte_attivo_debole_calante") <= k("ampiezza")
        assert k("ampiezza") <= k("opposti_rel") <= t.loc["gruppi","n"]
        assert k("neg_tutte") <= k("gruppi_res_neg") <= t.loc["gruppi","n"]
        assert k("zero_comuni") == k("nessun_vicino")
        if method == "lontana":
            for b in ct[ct.mercato == m].itertuples():
                assert b.n == t.loc[b.metrica,"n"]
                assert abs(b.osservata-t.loc[b.metrica,"media"]) < 1e-7
                assert abs(b.osservata_date-t.loc[b.metrica,"media_per_data"]) < 1e-7
                assert 0 <= b.controllo <= 1
print("OK · residui, calendario, coerenza dei conteggi e ponderazione per data")
