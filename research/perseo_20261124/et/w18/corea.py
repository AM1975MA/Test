"""Diagnosi dopo gli esiti. Riporta a IQQK soltanto le sostituzioni CSKR. Nessuna ottimizzazione."""
from motore import *
extend('TR');s=S['TR'];conto.carica=lambda m:Q[m];conto.griglia=lambda m,nominale:G[m]
k=list(s.q['tickers']).index('CSKR.MI');j=list(s.q['tickers']).index('IE00B0M63391')
base=original(s)[0]
z=np.load(P/'TR_Stretta_target.npz');ids=z['ids'];mask=ids==k
assert (base[mask]==j).all()
g=(np.where(mask,j,ids),*[z[c] for c in ['w','mode','brake','cap','shock']])
v,o,e=sim(s,g,audit=True)
np.savez_compressed(P/'senza_cambio_corea.npz',v=v,o=o)
print('A parità di tutti gli altri cambi, ripristinando il solo ETF coreano di partenza',v[-1],100*((v[-1]/1e4)**(365.2425/(s.d[s.end]-s.d[s.start]).days)-1),e)
