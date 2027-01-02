"""PR5. Uso del motore G3 e doppia contabilità per i cataloghi completi."""
import sys,inspect,hashlib,json
sys.path.insert(0,'pr2')
from base import *
from apprendi import market
from liquidita import assign
U=Path('priv5');O=Path('pr5/out')
def save5(r,k,private=False):
    pd.DataFrame(r).to_csv((U if private else O)/(k+'.csv'),index=False,float_format='%.12g')
def patch(s,t,new):
    assert s.count(t)==1,t
    return s.replace(t,new)
def variants():
    S['m2']=(2,.05,15,10)
    r=inspect.getsource(verifica.conto)
    r=patch(r,"else (.003,.005,.01)","else ((.0015,.001,.05) if sc[0]=='m' else (.003,.005,.01))")
    exec(r,vars(verifica))
def attach(e):
    m=e['m'];L=[]
    t=Path('gpriv/rep/f13/motore.py').read_text()
    t=patch(t,'pending[j]=target[j];miss+=1','pending[j]=target[j];miss+=1;incompleti.append((k,j,-wanted,-delta))')
    env={'incompleti':L};exec(t,env)
    ar=tuple(e[t] for t in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
    e['sim']=env['prepara'](e,ar,e['vol'])
    return L
def picker(choose):
    s=inspect.getsource(assign)
    s=patch(s,"def assign(e,g,ids,w,q,z):","def make(e,g,ids,w,q,z,rule,steps):")
    s=patch(s,"b=np.argmin(np.where(ok,dev,np.inf));d=candidates[b]",'''idx=np.flatnonzero(ok)
            b=choose(e,t,j,candidates,cap,corr,dev,idx,rule,steps,val)
            if b is None:continue
            assert b in idx
            d=candidates[b]''')
    d={'np':np,'pd':pd,'choose':choose};exec(s,d);return d['make']
def control(e,t,j,cand,cap,corr,dev,idx,rule,steps,val):
    i=idx[np.argmin(dev[idx])]
    steps.append(dict(t=t,date=e['days'][t],orig=j,alt=cand[i],n=len(idx),same=int(e['family'][j]==e['family'][cand[i]]),val=val,prima=cap[j],dopo=cap[cand[i]]))
    return i
def metrics(y,mo):
    x=monthly(y,mo)
    return dict(**risk(y,mo),r22=perf(x[M22]),r47=perf(x[M47]),r13=perf(x[M13]),r69=perf(x[~M13]),pos22=(x[M22]>0).sum(),pos47=(x[M47]>0).sum())
def residual(L):
    if not L:return dict(sedute=0,residui=0,episodi=0,senza_quote=0,max_attesa=0)
    a=np.array(sorted(L,key=lambda s:(s[1],s[0])))
    d=np.diff(np.r_[0,np.flatnonzero((np.diff(a[:,1])!=0)|(np.diff(a[:,0])!=1))+1,len(a)])
    return dict(sedute=len(np.unique(a[:,0])),residui=len(a),episodi=len(d),senza_quote=(a[:,3]==0).sum(),max_attesa=d.max())
def trace(e,y,o):
    k=o['day'].astype(int);v=o['qty']*o['price']
    cash=10000-np.cumsum(np.bincount(k,weights=v+o['fee'],minlength=len(y)));assert cash.min()>-1.e-6
    return dict(ordini=len(o),spese=o['fee'].sum(),cassa=100*(np.r_[10000,cash[:-1]]/y).mean())
def prima():
    variants();runW=picker(control);rows=[];counts=[];info=[];detail=[];data={}
    for m in AREAS:
        e=area(m);market(e);g='FULL'
        run,ids,w,q=sim(e,g);B=plans(q)['G6B'];steps=[]
        W,ev=runW(e,g,ids,w,q,load(file(e,g)),'WB',steps)
        std=load(file(e,g,'liq'))
        np.testing.assert_array_equal(W,std['alternative']);np.testing.assert_allclose(ev,std['eventi'],atol=1.e-6,rtol=0.)
        old=load(Path('priv4')/(m+'_full.npz'))
        z2=run('v2',B,audit=True,python=True)[0]
        W2,_=assign(e,g,ids,w,B,{'c1':z2})
        log=attach(e)
        for t in steps:info.append(dict(area=m,**t))
        n=np.array([v['n'] for v in steps])
        counts.append(dict(area=m,ingressi=len(ev),insufficienti=ev[:,4].sum(),sostituti=len(n),unico=(n==1).sum(),piu=(n>1).sum(),massimo=n.max(),stesso_gruppo=sum(t['same'] for t in steps)))
        for s in ['v2','m2','c2']:
            for k,plan in [('G6B',ids),('WB',W),('WB2',W2)]:
                if k=='WB2' and s!='v2':continue
                log.clear();y,o=run(s,B,plan,audit=True,python=True)
                if k=='WB2':
                    with np.load('priv4/ombra.npz') as ob:verify(y,o,ob[m+k+'y'],ob[m+k+'o'])
                elif s!='m2':verify(y,o,old[s+k],old[s+k+'o'])
                dat=m+s+k
                data[dat]=y;data[dat+'o']=o
                rows.append(dict(area=m,sc=s,mod=k,**metrics(y,e['mo']),**trace(e,y,o),**residual(log)))
                for a,j,v,f in log:detail.append(dict(area=m,sc=s,mod=k,data=e['days'][a],id=j,prezzo_precedente=e['pc'][a,j],da_vendere=v,vendute=f,mediana=e['med'][a,j],volume=e['vol'][a,j]))
        print(m,flush=True)
    save5(counts,'scelte');save5(rows,'volume');save5(info,'eventi',True);save5(detail,'parziali',True)
    np.savez_compressed(U/'repliche.npz',**data)
if __name__=='__main__':prima()
