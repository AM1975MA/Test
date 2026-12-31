import numpy as np,pandas as pd
from scipy.stats import rankdata,t
from regole import campi,Regola
from motore2 import prepara
from capienza import retro,verifica
from pathlib import Path
assert __debug__
P=Path('out');P.mkdir(exist_ok=True)
rng=np.random.default_rng(31122028)
res=[]
for H in (21,):
    a=[];b=[];c=[];d=[];count=0
    for run in range(1536):
        n,N=505,16
        eps=rng.normal(size=(n,N+1))
        # Incrementi i.i.d. nel tempo con fattore comune e media aritmetica zero.
        step=.012*eps[:,0,None]+.009*eps[:,1:]
        op=100*np.cumprod(1+step,axis=0)
        med=np.full_like(op,5e5);med[:,:4]=30
        vol=med.copy()
        e=dict(op=op,vol=vol,pc=np.vstack((op[0],op[:-1])),med=med,ok=op>0,
              div=op*0,bm=N-1,O=np.zeros((n,N+2)),cooldown_rule=np.zeros(n))
        r,adv=campi(e)
        ids=np.zeros((n,2),int);w=np.full((n,2),.5)
        ic=[]
        for h in range(65,n,H):
            ids[h:h+H]=rng.choice(4,2,replace=False)
            if h+1+H>=n:continue
            u=r[h-63:h]
            j=ids[h,0]
            score=-np.sum((u[:,4:-1]-u[:,j,None])**2,axis=0)
            future=(op[h+1+H,4:-1]/op[h+1,4:-1]-1)
            ic.append((score,future))
        p,q=map(lambda z:rankdata(z,axis=1),zip(*ic))
        a.append(np.mean(1-6*((p-q)**2).sum(1)/(11*120)))
        sim=prepara(e,(op,op,e['pc'],e['ok'],op,med,None),vol)
        rule=Regola('X',e,np.ones(N,bool),r,adv)
        y,o,*_=sim('USA',ids,w,np.ones(n),op*0+1,np.ones(n),65,n-1,lag=1,volume=.1,
            bp=0,fisso=0,intere=1,shock=False,variante='E',vincolo='J',quote=np.tile([1.,0.],(n,1)),
            bm=N-1,alloca=None,storico5=retro(e,.1))
        verifica(e,o,.1)
        ret=y[1:]/y[:-1]-1
        b.append(ret.mean());c.append(np.mean(ret**2));d.append(len(o))
        count+=int(len(o)>0)
    assert count>0
    # Sharpe di tutte le sedute lorde con scala comune. Inferenza per cammino indipendente.
    for name,val in [('IC',np.array(a)),('Sharpe',np.array(b)*np.sqrt(252/np.mean(c)))]:
        stat=val.mean()/val.std(ddof=1)*np.sqrt(len(val))
        pv=t.sf(abs(stat),df=len(val)-1)*2
        res.append(dict(H=H,metrica=name,percorsi=len(val),media=val.mean(),t=stat,p=pv,p_singolo=pv,con_ordini=count,movimenti=sum(d)))
df=pd.DataFrame(res)
df.to_csv(P/'replica21.csv',index=False)
print(df.to_string(index=False),flush=True)
assert df.loc[df.metrica=="Sharpe","p_singolo"].iloc[0]>.05
(P/'replica21.ok').write_text('controllo sintetico superato\n')
