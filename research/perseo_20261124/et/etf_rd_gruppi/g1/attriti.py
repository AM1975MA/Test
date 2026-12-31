"""A ordini invariati, quanto pesano le spese? Ogni mese riparte dal suo patrimonio iniziale storico."""
from analisi import *
from dati import data
from scipy.optimize import brentq
e,f,_=data('TR');z=np.load(P/'conti.npz');mo=z['mo'];op=e['op'];strong=z['strong']
a=np.arange(82)
masks=dict(intero=a>=0,triennio=(a>=24)&(a<60),ord22=z['ordinary'],forti13=strong,altri69=~strong,pre2024=a<48,dal2024=a>=48)
records=[]
for sc in ['c1','c2','s1','s2']:
  for n,key in zip(['11','12','13'],'TFZ'):
    with np.load(P/'rep'/('r'+n)/'TR_ordini.npz') as arc:o=arc['lungo_FULL_'+sc+'_'+key]
    nav=z[sc+'_'+key];t=o['day'].astype(int);b=o['id'].astype(int);j=np.searchsorted(mo,t,side='right')-1
    v=nav[mo];ret=v[1:]/v[:-1]-1;opening=op[t,b];paid=o['fee']
    def sum_m(x):return np.bincount(j,weights=x,minlength=82)
    fix=sum_m(np.ones(len(t)));var=sum_m(paid-1);notional=sum_m(abs(o['qty']*o['price']))
    bp=15 if sc[0]=='c' else 30;slip=.001 if sc[0]=='c' else .005
    np.testing.assert_allclose(var,notional*bp/1e4)
    adverse=(o['stop']==1)|((o['qty']<0)&(o['price']!=opening))
    spread=sum_m(abs(o['qty']*o['price'])*adverse*slip/(1-slip))
    for label,mask in masks.items():
        def apply(px=bp,fixed=1,undo=False):
            add=(fix*(1-fixed)+notional*(bp-px)/1e4+spread*undo)/v[:-1]
            return 100*(np.prod((1+ret+add)[mask])-1)
        p0=apply(0);breakpt=brentq(lambda p:apply(p),0,100) if p0>0 and apply(100)<0 else np.nan
        records.append(dict(regola=key,scenario=sc,periodo=label,mesi=mask.sum(),eseguiti=fix[mask].sum(),
             controvalore_medio_pct=100*(notional/v[:-1])[mask].mean(),costo_fisso=fix[mask].sum(),variabile=var[mask].sum(),
             slippage=spread[mask].sum(),netto=apply(),senza_fisso=apply(fixed=0),meta_variabile=apply(bp/2),
             senza_variabile=p0,senza_commissioni=apply(0,0),senza_commissioni_slippage=apply(0,0,True),pareggio_pb=breakpt))
save(records,'attriti')
