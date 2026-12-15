from pathlib import Path
import os,sys
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import pandas as pd,numpy as np
E=Path(__file__).resolve().parent
P=E.parent
W=E/'work';O=E/'out'
for p in (W,O):p.mkdir(exist_ok=True)
R=P/'inputs/Perseo_F29/frozen'
DEP=P/'deps'
TICKERS='SC0X SPYK ESIT CEMR MJMT CEMQ AMEQ LGWT SXRV QDVE XDWT VVSM XAIX 2B76 USPY IS3R SEC0 LSMC CBRS L0CK W1TB WTEJ IROB XMLD WTI2 ESP0 XFIN 2B79 SN5R DPGA BATE XMLH'
ADD=[x+'.DE' for x in TICKERS.split()]
def catalog():
    b=pd.read_csv(R/'project/u64/results/CATALOGO_TR.csv').set_index('symbol').loc[ADD].copy()
    assert b.index.is_unique and b['isin'].is_unique and (b.xetra_status=='ADMITTED').all() and (b.status=='AMMISSIBILE').all()
    assert not set(b['isin'])&set(pd.read_csv(P/'et46/out/eu_universe.csv').query('in_base')['isin'])
    return b
def save(f,n):
    pd.DataFrame(f).to_csv(O/(n+'.csv'),index=False,float_format='%.14g')
