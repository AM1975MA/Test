"""Diagnosi sui piani fissati. Scarti logaritmici additivi e saldi verificati."""
from pathlib import Path
import numpy as np,pandas as pd,sys
U,W,O=map(Path,sys.argv[1:4])
areas=['TR','USA','EU']
dati=[];sintesi=[];conti=[];tratti=[]
def save(x,k):pd.DataFrame(x).to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
for m in areas:
    for folder,label in [('verifica_conto','principale'),('controllo_stallo','sensibilita')]:
        x=pd.read_csv(Path(__file__).parent/folder/f'conti_{m}.csv')
        assert len(x)==128 and x.errori.sum()==0
        conti.append(dict(area=m,prova=label,conti=x.conti.sum(),saldi=x.saldi.sum(),ordini=x.ordini.sum(),
                          errore=x.errore_max.max(),errori=x.errori.sum()))
    mot=pd.read_csv(W/f'{m}_decisioni.csv').query("gruppo=='FULL'").set_index('t')
    with np.load(W/f'{m}_nav.npz') as nav,np.load(W/f'{m}_piani.npz') as pp,np.load(U/f'{m}_piani.npz') as p0:
        dd=pd.DatetimeIndex(nav['days']);mo=np.flatnonzero(~dd.to_period('M').duplicated())
        ref=pd.read_csv(O/'mensili.csv').query("area==@m").set_index('t')
        def div(a,b):
            y=(a['FULL_F_ids']!=b[0])&(b[1]>0)
            return y.any(1)|(a['FULL_F_q']!=b[2]).any(1)
        def pl(a,k):return [a['FULL_'+k+'_'+v] for v in ['ids','w','q']]
        diff=div(pp,pl(p0,'T'));ng=div(pp,pl(pp,'N'))
        for i,(l,r) in enumerate(zip(mo,mo[1:])):
            u=mot.loc[i];f=ref.loc[i]
            dati.append(dict(area=m,mese=f.mese,stallo=u.stall,scelta=u.F,variabili=u.M,indice_ok=u.positivo,
                diversi_T=diff[l:r].sum(),diversi_N=ng[l:r].sum(),H=f.H,T=f['T'],Q=f.Q,F=f.F,N=f.N,
                divario=f.F-f['T'],delta_log=100*np.log((100+f.F)/(100+f['T']))))
        for a,b,tag in [(0,47,'fino_nov23'),(24,47,'gen22_nov23'),(33,36,'ott_dic22'),(36,47,'gen_nov23'),(48,82,'dal24'),(0,82,'tutto')]:
            ra=ref.iloc[a:b]
            for k in ['I','H','T','Q','F','N','P','S','O','Y']:
                z=ra[k].values;forti=ra.H.values>=10
                def valore(t):return 100*np.expm1(np.log1p(t/100).sum())
                tratti.append(dict(area=m,regola=k,periodo=tag,n=len(z),n_forti=sum(forti),rendimento=valore(z),
                                  forti=valore(z[forti]),altri=valore(z[~forti]),sopra10=(z>=10).sum(),
                                  delta_log_T=100*np.log((100+z)/(100+ra['T'].values)).sum()))
        for k in ['F','U','O','Y','N','M']:
            tab=pl(pp,k);r0=pl(p0,'T')
            upd=((tab[0]!=r0[0])&(r0[1]>0)).any(1)|(tab[2]!=r0[2]).any(1)
            t=np.flatnonzero(upd[:-1]);h=np.load(W/f'{m}_FULL_fit.npz')['h'][0]
            sintesi.append(dict(area=m,regola=k,primo=str(dd[t[0]])[:10] if len(t) else '',giorni=len(t),
                                 mesi=len(set(dd[t].to_period('M'))),prima_del_ranking=(t<h).sum(),dal2024=(t>=mo[48]).sum()))
save(dati,'attribuzione');save(tratti,'periodi');save(conti,'contabilita');save(sintesi,'modifiche')
