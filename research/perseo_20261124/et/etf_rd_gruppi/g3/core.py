"""Motore F13 integrale con soli punti di ripresa e ampiezza della franchigia."""
import sys,time,numpy as np,pandas as pd
from pathlib import Path
sys.path.insert(0,'f23/audit')
import verifica
assert __debug__
P=Path('g3priv')
G=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
S={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50)}
def replica():
    p=Path('gpriv/rep/f13/motore.py');s=p.read_text()
    def change(a,b,n=1):
        nonlocal s
        assert s.count(a)==n
        s=s.replace(a,b)
    change('quote=None,bm=None):','quote=None,bm=None,store=None,restore=None,band=.01):')
    change('for k in range(start,end+1):','''if restore is not None:
            cash,acc,cd,last_f,last_cash,force,*obj=restore
            pos,gates,cost,watch,pending,urgent,memo,last=[v.copy() for v in obj]
        for k in range(start,end+1):
            if store is not None and k in store:
                store[k]=(cash,acc,cd,last_f,last_cash,force)+tuple(v.copy() for v in (pos,gates,cost,watch,pending,urgent,memo,last))''')
    change('if k==end or h<start:continue','if k==end or (restore is None and h<start):continue')
    change('<prev*.01:', '<prev*band:',2)
    scope={};exec(compile(s,'motore_ripresa.py','exec'),scope)
    return scope['prepara']
def load(path):
    with np.load(path) as a:return dict(a)
def key(g,s,x):return 'lungo_'+g+'_'+s+'_'+x
def area(m):
    e=load('sim8/'+m+'_mercato.npz');e['ix']=np.arange(e['op'].shape[1]);e['m']=m
    ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
    e['sim']=replica()(e,ar,e['vol'])
    e['pp']=load('sim13r/'+m+'_piani.npz')
    t=pd.read_csv('tmp8/data/W17/privato/universo.csv')
    with np.load('tmp8/data/Perseo_F29/frozen/corrette/'+m+'.npz') as raw:
        t=t[t.market==m].set_index('ticker').loc[raw['names']]
    e['family']=pd.factorize(t.gruppo17)[0];e['meta']=t
    e['prev']=np.load('orig/run/'+m+'_piani.npz')
    e['ref']=np.load('sim13r/'+m+'_nav.npz')
    e['orders']=np.load(P/('sim13r/'+m+'_ordini.npz'))
    return e
def ctx(e,g):
    m=e['m'];n=len(e['days']);nc=e['op'].shape[1]
    ids,w,q=[e['pp'][g+'_Z_'+k] for k in ('ids','w','q')]
    mode,br,cp,shock=(e['prev'][g+'_'+r] for r in ['mode','br','cap','shock'])
    with np.load('orig/work/W31/privato/distanze/'+g+'_I.npz') as z:base=z[m]
    dist=base if br.all() else np.where(br[:,None],base,.055)
    def sim(sc,quote=q,start=0,end=n-1,**kw):
        lag,volume,bp,slip=S[sc]
        return e['sim'](m,ids,w,mode,dist,cp,start,end,lag=lag,volume=volume,bp=bp,slip=slip,intere=1,shock=shock,
            variante='E',vincolo='J',quote=quote,bm=int(e['bm']),**kw)
    def audit(sc,y,o,quote=q):
        return verifica.conto(e,sc,0,ids,w,quote,br,cp,dist,y,o)
    # La prima data attiva del mese è identificabile in avanti anche dopo cassa.
    pair=np.sort(np.where(w>0,ids,nc),axis=1)
    change=np.any(pair!=np.roll(pair,1,axis=0),axis=1)
    month=np.searchsorted(e['mo'],np.arange(n),side='right')-1
    active=(w.sum(1)>0)&(q[:,0]>0)
    first=np.flatnonzero(active)
    change[first[np.unique(month[first],return_index=True)[1]]]=True
    h=np.flatnonzero(active&change&(np.arange(n)>=63)&(np.arange(n)<n-1))
    stops=np.flatnonzero(np.any(pair!=np.roll(pair,1,axis=0),axis=1))
    end=np.minimum(h+10,np.r_[stops,n][np.searchsorted(stops,h,side='right')])
    return ids,w,q,sim,audit,h,end
def adjust(q,h,end,y):
    mask=np.zeros(len(q),bool)
    for i,j in zip(h[y],end[y]):mask[i:j]=True
    a=q.copy();a[mask,0]*=.5
    return a
def file(e,g,tag='state'):return P/(e['m']+'_'+g+'_'+tag+'.npz')
def generate(e,g):
    m=e['m'];ids,w,q,sim,audit,h,end=ctx(e,g);n=len(e['days'])
    ref={};chg=[];checks=[]
    for sc in S:
        lag=int(sc[-1]);reg={t+lag:None for t in h} if sc[0]=='c' else {}
        y,o,l,c=sim(sc,store=reg)
        np.testing.assert_array_equal(y,e['ref'][key(g,sc,'Z')])
        np.testing.assert_array_equal(o,e['orders'][key(g,sc,'Z')])
        a=audit(sc,y,o)
        ref[sc]=y;ref[sc+'o']=o
        checks.append((a['saldi'],len(o),a['errore_max'],a['cassa_min']))
        if sc[0]!='c':continue
        effects=np.full((len(h),8),np.nan)
        for i,(t,b) in enumerate(zip(h,end)):
            k=t+lag
            if k+21>=n:continue
            val=dict(start=k,end=k+21,restore=reg[k])
            z,ord0,*_=sim(sc,**val)
            np.testing.assert_array_equal(z,y[k:k+22])
            np.testing.assert_array_equal(ord0,o[(o['day']>=k)&(o['day']<k+21)])
            v=q.copy();v[t:b,0]*=.5
            alt,ord1,*_=sim(sc,v,**val)
            effects[i,:3]=np.log(alt[[5,10,21]]/z[[5,10,21]])
            effects[i,3:]=[len(ord0),len(ord1),ord0['fee'].sum(),ord1['fee'].sum(),z[0]]
        chg.append(effects)
    np.savez(file(e,g),h=h,end=end,checks=np.array(checks),effects=np.stack(chg,axis=1),**ref)
if __name__=='__main__':
    for m in ['TR','USA','EU']:
        e=area(m);start=time.time()
        for g in sys.argv[1:] or G:
            if not file(e,g).exists():generate(e,g)
            print(m,g,round(time.time()-start,1),flush=True)
