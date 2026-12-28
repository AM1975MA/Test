from pathlib import Path
import numpy as np,pandas as pd,os,sys,multiprocessing as mp
p=Path(__file__).resolve().parent
root=p.parent
q=p/'privato'
aree=['TR','USA','EU'];gruppi=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
controlli='BP TEMPI RELATIVA ME_D ST_MERCATO'.split()
nuove='QUATTRO GRADI META CASSA SCAMBIO LIBERA CONTINUA QUOTE DIRETTA DUE_VERSI NEUTRA SENZA_VETO DOPO CONSENSO COSTO_DOPPIO H02 H05 H10 H21 BP_Q BP_GRADI'.split()
selezione=['ADATTA','CRESCITA']
nomi=controlli+nuove+selezione
rosa='TEMPI GRADI QUATTRO META CASSA CONTINUA DOPO CONSENSO'.split()
scene=['positivo','ritardo','vol10','cap_rit','vol1','base22','base24']
confronti=[(k,'BP') for k in nomi[1:]]+[(k,'TEMPI') for k in nomi[2:]]+[('QUATTRO',b) for b in ['GRADI','SENZA_VETO','DIRETTA','DUE_VERSI','NEUTRA','CONTINUA','DOPO','CONSENSO','RELATIVA','ME_D','ST_MERCATO','SCAMBIO','LIBERA','COSTO_DOPPIO']]+[('ADATTA','CRESCITA'),('ADATTA','QUATTRO'),('BP_Q','BP_GRADI')]
assert len(confronti)==len(set(confronti))
def save(tag,df):df.to_csv(p/(tag+'.csv'),index=False,float_format='%.11g')
def metric(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[...,1:]/v[...,:-1]-1;dd=100*(v/np.maximum.accumulate(v,-1)-1.)
    cagr=100*((v[...,-1]/v[...,0])**(1/y)-1);loss=dd.min(-1)
    ds=np.minimum(0.,rr);risk=np.sqrt((ds*ds).mean(-1))
    return dict(CAGR=cagr,maxDD=loss,Calmar=cagr/np.maximum(1.e-10,-loss),Sortino=rr.mean(-1)*np.sqrt(252)/np.maximum(1.e-10,risk))
