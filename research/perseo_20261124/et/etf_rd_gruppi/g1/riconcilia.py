"""Riscontro sui piani TR integrali e sulle scritture, prima dell'analisi dei gruppi."""
from pathlib import Path
import numpy as np, pandas as pd, sys
sys.path.insert(0,"f23/audit")
import verifica as audit
assert __debug__
P=Path('gpriv/rep')
with np.load('sim8/TR_mercato.npz') as z:e=dict(z)
n,N=e['op'].shape
e['ix']=np.arange(N)
ix=e['ix']; mo=e['mo']; bm=int(e['bm']); days=e['days']
with np.load('orig/run/TR_piani.npz') as z:br,cap=z['FULL_br'],z['FULL_cap']
with np.load('orig/work/W31/privato/distanze/FULL_I.npz') as z:dist=z['TR']
with np.load('sim3/TR_nav.npz') as z:H=z['lungo_FULL_c1_H']
strong=H[mo[1:]]/H[mo[:-1]]>=1.1-1.e-12
ordinarie=(np.arange(82)>=24)&(np.arange(82)<47)&~strong
assert strong.sum()==13 and ordinarie.sum()==22
def read(root,file,key):
    with np.load(P/root/('TR_'+file+'.npz')) as z:return z[key]
stats=[];plans=[]; vals={}
def collect(v,sc,nome,orders,err,expo,liq,bloq):
    a=np.log(v[mo[1:]]/v[mo[:-1]])
    age=np.arange(n)-np.maximum.accumulate(np.where(v>=np.maximum.accumulate(v),np.arange(n),0))
    stats.append(dict(conto=nome,scenario=sc,finale=v[-1],cagr=100*np.expm1(a.sum()*365.2425/((days[-1]-days[0])/np.timedelta64(1,'D'))),
        dd=100*(v/np.maximum.accumulate(v)-1).min(),vol_ann=100*np.std(np.diff(np.log(v)))*np.sqrt(252),
        r2224=100*np.expm1(a[24:60].sum()),ord22=100*np.expm1(a[ordinarie].sum()),forti=100*np.expm1(a[strong].sum()),
        altri69=100*np.expm1(a[~strong].sum()),stallo2224=(age[mo[24]+1:mo[60]+1]>=63).sum(),
        ordini=len(orders),commissioni=orders['fee'].sum(),errore_saldi=err,investito_medio_pct=expo,liquidita_min=liq,vincoli=bloq))
    vals[sc+'_'+nome]=v
for sc in ['c1','c2','s1','s2']:
    prev=None
    for v,nome in [('11','T'),('12','F'),('13','Z')]:
        k='lungo_FULL_'+sc+'_'+nome
        orig='sim'+v+('r' if v=='13' else '')
        live='r'+v
        def match(f,t):
            a=read(orig,f,t);b=read(live,f,t)
            np.testing.assert_array_equal(a,b,err_msg=k+' '+t)
            return b
        ids,w,q=tuple(match('piani','FULL_'+nome+'_'+tag) for tag in ('ids','w','q'))
        y=match('nav',k);o=match('ordini',k)
        if sc=='c1' and prev is not None:
            def diff(mask):
                j=np.flatnonzero(mask[:-1])
                return len(j),str(days[j[0]])[:10] if len(j) else ''
            i0,w0,q0=prev
            for key,mask in [('nomi',((ids!=i0)&((w>0)|(w0>0))).any(1)),('pesi',(w!=w0).any(1)),('quote',(q!=q0).any(1))]:
                count,first=diff(mask);plans.append(dict(passaggio='T-F' if nome=='F' else 'F-Z',campo=key,sedute=count,prima=first))
        prev=ids,w,q
        a=audit.conto(e,sc,0,ids,w,q,br,cap,dist,y,o)
        _,t,j,l=audit.intervalli(o['day'].astype(int),o['id'].astype(int),o['qty'],n)
        invested=np.bincount(t,weights=l*e['op'][t,j],minlength=n)
        collect(y,sc,nome,o,a['errore_max'],100*(invested/y).mean(),a['cassa_min'],a['oltre_due'])
    # Indice di archivio, primo piano al giorno zero. Si consente solo un acquisto.
    lag=int(sc[1]); bp,part=(.0015,.10) if sc[0]=='c' else (.003,.01)
    for t in range(lag,n):
        px=e['op'][t,bm]; p=e['pc'][t,bm]; limit=min(e['med'][t,bm],e['vol'][t,bm])*part
        if not (e['ok'][t,bm] and 0<px<=p*1.02 and limit>=1):continue
        units=int(min(limit,9999/(1.02*p*(1+bp))))
        if units:break
    fee=1+units*px*bp;cash=10000-units*px-fee;assert cash>=0
    y=np.full(n,10000.);y[t+1:]=cash+units*(e['op'][t+1:,bm]+np.cumsum(e['div'][t+1:,bm]))
    collect(y,sc,'Indice',np.array([(fee,)],dtype=[('fee','f8')]),0,100*((y[t+1:]-cash)/y[t+1:]).sum()/n,cash,0)
pd.DataFrame(stats).to_csv('g1/replica.csv',index=False,float_format='%.10g')
pd.DataFrame(plans).to_csv('g1/piani.csv',index=False)
np.savez('gpriv/conti.npz',days=days,mo=mo,strong=strong,ordinary=ordinarie,**vals)
print('OK',n*12,'saldi e',sum(r['ordini'] for r in stats if r['conto']!='Indice'),'eseguiti')
