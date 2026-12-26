"""Verifica indipendente delle traiettorie W09 e contabilità con arrotondamenti e stress."""
import sys,os
from pathlib import Path
import numpy as np,pandas as pd
import conto
from functools import lru_cache
B=conto.ROOT/'W10';R=conto.ROOT/'rebuild/senza'
sys.dont_write_bytecode=True
os.chdir(conto.ROOT/'D2')
sys.path.insert(0,str(Path('et188').resolve()))
import conti as co,model
def grids(m):
    q=conto.carica(m).copy()
    q['risk_mode']=q['risk_mode'].astype(np.uint8)
    return q
model.loadq=grids
@lru_cache(None)
def new(m,typ):
    with np.load(R/f'plans_{m}_{typ}.npz') as f:return f['plan'],f['mode']
model.choices=new
pred=np.load(R/'s11.npy')
def check(m,start,end,nav,f,dist,intere,lag,bp,slip,volume,nominale):
    op,lo,pc,obs,_,med,div=conto.griglia(m,nominale)
    i=f['day'].astype(int);j=f['id'].astype(int);st=f['stop']>0
    assert (i>=start).all() and (i<end).all() and obs[i,j].all()
    px=op[i,j].copy()
    cut=pc[i[st],j[st]]*(1.-dist[i[st]-lag,j[st]])
    assert ((lo[i[st],j[st]]<=cut)|(px[st]<=cut)).all()
    px[st]=np.minimum(cut,px[st])*(1.-slip/10000.)
    np.testing.assert_allclose(f['price'],px)
    if intere: assert np.all(f['qty']==np.floor(f['qty']))
    if intere:
        order=np.where(st,2,np.where(f['qty']>0,1,0))
        assert np.all(np.diff(i*3+order)>=0)
        assert np.max(np.cumsum(f['qty']*px+f['fee']),initial=0.)<=10000.+1.e-6
    if volume: assert np.all(f['qty']<=volume*med[i,j]+1.e-9)
    amounts=f['qty']*px
    np.testing.assert_allclose(f['fee'],1+abs(amounts)*bp/10000.)
    u,inv=np.unique(j,return_inverse=True)
    ht=np.zeros((len(nav)-1,len(u)))
    np.add.at(ht,(i-start,inv),f['qty'])
    ht=np.cumsum(ht,axis=0)
    cash=10000.-np.bincount(i-start,amounts+f['fee'],minlength=len(nav)-1).cumsum()
    assert ht.min(initial=0)>=-1e-6 and cash.min()>-1e-5
    v=cash+(ht*op[start+1:end+1,u]).sum(1)
    if nominale:v+=np.cumsum((ht*div[start+1:end+1,u]).sum(1))
    err=np.max(abs(v-nav[1:]))
    assert err<1.e-6
    return err,cash.min()
def verifica(real):
    ref=np.load('../W09/storico_nav.npz');old=np.load('../W09/storico_ordini.npz')
    out=[]
    for m in ['TR','EU','USA']:
        z=model.market(m);n=z.n
        for key in ['E0414','S11']:
            rec=co.recipes[key];t=model.path(m,0,rec.typ)
            ids,w=co.apply(t,pred,rec,output=True)
            dist,cap,shock=co.inputs(z,t,key)
            for scenario,lag,bp,slip,intere,volume in [('base',0,15,0,0,0),('lag',1,15,0,0,0),('stop50',0,15,50,0,0),('lag50',1,15,50,0,0),('intere',0,15,10,1,0),('stress',1,30,50,1,.01)]:
                start=z.days.searchsorted('2024-01-01') if intere else 0
                nom=bool(real and m=='TR' and intere)
                nav,f,b=conto.simula(m,ids,w,t.mode,dist,cap,start,n-1,lag,bp,slip,intere,volume,shock,nom)
                err,minimum=check(m,start,n-1,nav,f,dist,intere,lag,bp,slip,volume,nom)
                dif=np.nan
                if not intere:
                    lab=m+'_'+key+'_'+scenario
                    dif=np.max(abs(nav-ref[lab]))
                    np.testing.assert_allclose(nav,ref[lab],atol=1.e-6,rtol=0.)
                    for col in f.dtype.names:np.testing.assert_allclose(f[col],old[lab][col],atol=1.e-6,rtol=0.)
                out.append([m,key,scenario,nom,len(nav),len(f),b,dif,err,minimum])
                print(*out[-1],flush=True)
    pd.DataFrame(out,columns='area modello scenario nominale date ordini limiti delta_W09 errore_nav minimo_cassa'.split()).to_csv(B/'conto_test.csv',index=False)
if __name__=='__main__':verifica('--nominale' in sys.argv)
