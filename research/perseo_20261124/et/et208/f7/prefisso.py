"""Verifica M4 e M5 con storico interrotto per tutte le aree, senza cache di fit."""
import sys
sys.path.insert(0,'eq12')
from fattori import *
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
D=Path('../et208/f7')
v=pd.read_pickle(T/'fattori')
cols=['D_LIST','ridge_raw','top_raw','beta','alpha_ctrl','volratio','risk_neutral','W21']
rows=[]
for d in ['2024-06-14','2025-06-30']:
 ev,log=stima(d,[estrai(m,d) for m in M])
 ref=v[v.date<=d]
 assert (ev.known<ev.date).all()
 np.testing.assert_array_equal(ev[['market','date','ticker']],ref[['market','date','ticker']])
 np.testing.assert_allclose(ev[cols],ref[cols],equal_nan=True,rtol=0,atol=1.e-10)
 err=np.nanmax(abs(ev[cols].values-ref[cols].values))
 rows.append([d,len(ev),len(log),err])
pd.DataFrame(rows,columns='taglio righe fit errore_massimo'.split()).to_csv(D/'prefisso.csv',index=False)
