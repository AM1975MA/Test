"""F22, diagnosi TR c1 delle scelte effettive che riducono la rotazione."""
from pathlib import Path
import numpy as np,pandas as pd
from criteri import eta
from segnali import variabili
from modelli import politica
from motore import prepara
def load(file):
    with np.load(file) as z:return dict(z)
def leggi(file,chiave):
    with np.load(file) as z:return z[chiave]
base=Path('sim22')
e=load('sim8/TR_mercato.npz')
d=load('orig/run/TR_piani.npz')
days,mo=e['days'],e['mo']
arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med','div'))
sim=prepara(e,arrays,e['vol'])
ids,w,q=[leggi('sim13r/TR_piani.npz','FULL_Z_'+f) for f in ('ids','w','q')]
mode,br,cp,shock=(d['FULL_'+k] for k in ['mode','br','cap','shock'])
dist=np.where(br[:,None],leggi('orig/work/W31/privato/distanze/FULL_I.npz','TR'),.055)
def v(k):return leggi(base/'TR_nav.npz','lungo_FULL_c1_'+k)
calc=variabili(e,leggi('sim3/TR_nav.npz','lungo_FULL_c1_H'),v('Z'))
model=load(base/'TR_FULL_c1_fit.npz')
fit=load('sim17r/TR_FULL_fit.npz')
age=eta(v('g'));month=np.minimum(81,np.searchsorted(mo,np.arange(len(days)),side='right')-1)
cfg=dict(lag=1,bp=15,slip=10,intere=1,volume=.1,shock=shock,variante='E',vincolo='J',quote=q,bm=int(e['bm']),
    flags=np.full(len(days),6,np.int8),calc=calc,fit=fit,month=month)
def stallo(x):
    st=eta(x)>=63
    return np.array([st[mo[a]+1:mo[b]+1].sum() for a,b in [(24,60),(0,82),(48,60)]])
def pct(x):return (x-1)*100
out=[];nav={};orders={}
for name in 'PT':
    kk='lungo_FULL_c1_'+name
    orig=v(name);od=leggi(base/'TR_ordini.npz',kk)
    eventi=[];reg=[]
    dec=politica(e,name,month,model,15,age,reg)
    x,o,_,_=sim('TR',ids,w,mode,dist,cp,0,mo[-1],decidi=dec,stati=eventi,**cfg)
    assert np.array_equal(x,orig) and np.array_equal(o,od)
    np.testing.assert_array_equal(np.array(reg),leggi(base/'TR_azioni.npz',kk))
    pol=politica(e,name,month,model,15,age)
    for i,(z,snap) in enumerate(eventi):
        quota=reg[i][9]
        if quota==1:continue
        h,k=z[:2];ph=orig[k]
        for alt in (0.,.5,1.):
            if alt==quota:continue
            def simula(t):return alt if t[1]==k else pol(t)
            y,a,ll,cc=sim('TR',ids,w,mode,dist,cp,k,mo[-1],decidi=simula,ripresa=snap,**cfg)
            assert y[0]==ph and ll[-1]<1.e-6 and cc['anticipati']==cc['nuovi_gap']==cc['attese_dati']==0
            pad=np.r_[orig[:k],y]
            # Il prefisso esclude l'asta modificata. Un primo caso per regola rifatto anche dall'inizio.
            if not any(r['regola']==name for r in out):
                x0,a0,_,_=sim('TR',ids,w,mode,dist,cp,0,mo[-1],decidi=simula,**cfg)
                np.testing.assert_array_equal(x0,pad);np.testing.assert_array_equal(a0[a0['day']>=k],a)
            p=stallo(pad)-stallo(orig)
            key=f'{name}_{i}_{int(alt*100)}';nav[key]=y;orders[key]=a
            def rendimento(n,ar):return pct(ar[k+n]/ph) if k+n<len(pad) else np.nan
            r=dict(regola=name,mese=str(days[k])[:7],scelta=quota,alternativa=alt,calma=int(reg[i][10]),indice=int(reg[i][22]),coppia=int(reg[i][23]),
                originale3=rendimento(3,orig),nuovo3=rendimento(3,pad),originale10=rendimento(10,orig),nuovo10=rendimento(10,pad),
                d_stallo36=p[0],d_stallo82=p[1],d_stallo24=p[2],d_finale_pct=pct(pad[-1]/orig[-1]),
                d_rendimento36=pct(pad[mo[60]]/pad[mo[24]])-pct(orig[mo[60]]/orig[mo[24]]),
                delta_costi=a['fee'].sum()-od['fee'][od['day']>=k].sum())
            out.append(r)
    print(name,len(out),flush=True)
pd.DataFrame(out).to_csv('f22/risultati/propagazione.csv',index=False,float_format='%.10g')
np.savez_compressed(base/'rami_lunghi.npz',**nav)
np.savez_compressed(base/'eseguiti_lunghi.npz',**orders)
