"""G6C. Effetti da ordini e posizioni ultrattivi dopo l'episodio."""
from livello import *
from pesi import effect
def split(y,o,e,j):
    inv=inventory(e,y,o);r=np.diff(y)/y[:-1]
    mult=np.divide(np.log1p(r),r,out=np.ones_like(r),where=r!=0)
    ret=1.e4*inv['rets']*mult[:,None]
    weight=np.zeros((len(y),len(j)+1));weight[:,np.searchsorted(j,inv['names'])]=inv['mv']/y[:,None]
    weight[:,-1]=(inv['cash']+inv['rights'])/y
    np.testing.assert_allclose(weight.sum(1),1.,atol=1.e-10,rtol=0)
    return ret,weight
def timing(e,idx,sc,fast,audit,obj,intv,mat,series,tape):
    m=e['m'];t,d,up=intv[idx];lag=int(sc[-1]);k=t+lag;z=d+lag
    qq=obj['B'].copy();qq[t:d]=obj['I150'][t:d]
    a,o,_=fast(sc,qq);audit(sc,a,o,qq)
    b,v=mat[sc+'B'],mat[sc+'Bo']
    j=np.union1d(o['id'],v['id'])
    u,w=split(b,v,e,j);p,x=split(a,o,e,j)
    delta=u-p;dd=delta.sum(1);dist=.5*np.abs(w-x).sum(1)*100
    np.testing.assert_allclose(np.cumsum(dd),1.e4*np.log(b[1:]/a[1:]),atol=1.e-7,rtol=0)
    assert np.abs(dd[:k]).sum()<1.e-8 and np.abs(dd.sum()/1.e4-mat[sc+'ab'][idx,2])<1.e-9
    for name,l,r in [('episodio',k,z),('ripristino',z,z+10),('seguito',z+10,len(dd)),('totale',k,len(dd))]:
        l=min(l,len(dd));r=min(r,len(dd));dx=dd[l:r];s=delta[l:r].sum(0)
        series.append(dict(area=m,scenario=sc,episodio=idx+1,provenienza='basso' if up else 'alto',fase=name,sedute=r-l,
            effetto_pb=dx.sum(),strumenti_pb=s[0],scarto_pb=s[1],spese_pb=s[2],distanza_iniziale=dist[l],distanza_finale=dist[r],
            massimo_peso=dist[l:r+1].max(),oltre_1pp=(dist[l:r]>1).sum(),giorno_max=dx.max(initial=0),giorno_min=dx.min(initial=0),
            senza3=dx.sum()-np.maximum(0,np.sort(dx)[-3:]).sum()))
    if m=='TR' and idx==3:
        for i in range(k,len(dd)):
            tape.append(dict(scenario=sc,seduta=i,effetto=dd[i],strumenti=delta[i,0],scarto=delta[i,1],spese=delta[i,2],distanza=dist[i],cassa_peso=w[i,-1]-x[i,-1]))
def factorial(e,g,fast,audit,obj,intv,mat,rows,pieces):
    m=e['m'];mo=e['mo'];b=getclosurevars(audit).nonlocals
    ids,w,q,sim,*_=ctx(e,g)
    s=inspect.getsource(verifica.conto)
    s=change(s,'(.0015,.001,.1) if sc[0]==\'c\' else (.003,.005,.01)','config')
    ns=verifica.__dict__.copy();exec(s,ns)
    for lag in (1,2):
        paths={};plan={i:obj[i] for i in ('I150','B')}
        if m=='TR':
            t,d,_=intv[3];qq=obj['B'].copy();qq[t:d]=obj['I150'][t:d];plan['X']=qq
        for bit in range(8):
            fee=30 if bit&1 else 15;limit=.01 if bit&2 else .1;slip=50 if bit&4 else 10
            ns['config']=(fee/10000.,slip/10000.,limit)
            sc='k'+str(lag);S[sc]=(lag,limit,fee,slip)
            for tag,qq in plan.items():
                y,o,_=fast(sc,qq)
                v=ns['conto'](e,sc,0,ids,w,qq,b['br'],b['cp'],b['dist'],y,o)
                verify(y,o,*sim(sc,qq)[:2])
                if bit in (0,7) and tag!='X':
                    k=('s' if bit else 'c')+str(lag)+tag;verify(y,o,mat[k],mat[k+'o'])
                paths[tag,bit]=monthly(y,mo)
                rows.append(dict(area=m,lag=lag,fee=fee,volume=limit,stop=slip,regola=tag,**metric(y,mo),ordini=len(o),errore=v['errore_max']))
            del S[sc]
        for tag,ref in ([('B','I150'),('B','X')] if m=='TR' else [('B','I150')]):
            dif={i:1.e4*(paths[tag,i]-paths[ref,i]) for i in range(8)}
            u=effect(dif)
            for mask in ['intero','ord22','forti','altri69']:
                sel=MASK[mask];x=[u[i][sel].sum() for i in [1,2,4]]
                pieces.append(dict(area=m,lag=lag,contrasto=tag+'-'+ref,periodo=mask,base=dif[0][sel].sum(),stress=dif[7][sel].sum(),
                    tariffa=x[0],capienza=x[1],stop=x[2]))
def group(e,g,full,rows,diag):
    mat=load(D6/f'TR_{g}_B.npz');fast,audit,ids,w,q,h,end=compiled(e,g)
    obj,intv=mix(q);mo=e['mo'];sel=q[:,1]==.25
    fixed=np.zeros(len(q),bool)
    for t,d,_ in full:fixed[t:d]=True
    diag.append(dict(gruppo=g,episodi=len(intv),giorni25=sel.sum(),comuni=(sel&fixed).sum(),solo_meta=(sel&~fixed).sum(),solo_catalogo=(fixed&~sel).sum(),
           budget_ridotto=(sel&(q.sum(1)<1)).sum(),ridotto=(sel&(w.sum(1)<1)).sum()))
    for sc in S:
        base=monthly(mat[sc+'B'],mo)
        for ii,(t,d,up) in enumerate(full):
            qq=obj['B'].copy();qq[t:d]=obj['I150'][t:d]
            y,o,_=fast(sc,qq);audit(sc,y,o,qq)
            dx=1.e4*(base-monthly(y,mo))
            rows.append(dict(gruppo=g,scenario=sc,episodio=ii+1,identico=((intv[:,0]==t)&(intv[:,1]==d)).sum(),
                 comuni=sel[t:d].sum(),effetto=dx.sum(),ord22=dx[MASK['ord22']].sum(),forti=dx[MASK['forti']].sum()))
        # Quota su date di calendario condivise e non, scomposizione simmetrica.
        values={}
        for bit in range(4):
            pick=(fixed&bool(bit&1))|(~fixed&bool(bit&2))
            qq=np.where(pick[:,None],obj['B'],obj['I150'])
            y,o,_=fast(sc,qq);audit(sc,y,o,qq);values[bit]=1.e4*monthly(y,mo)
        v=values;cm=.5*(v[1]-v[0]+v[3]-v[2]);other=v[3]-v[0]-cm
        for tag,j in zip(['comuni','diverse'],[cm,other]):
            rows.append(dict(gruppo=g,scenario=sc,episodio=tag,identico=0,comuni=0,effetto=j.sum(),ord22=j[MASK['ord22']].sum(),forti=j[MASK['forti']].sum()))
def main():
    series=[];tape=[];rows=[];pieces=[];halves=[];diag=[]
    for m in AREAS:
        e=area(m);g='FULL';mat=load(D6/f'{m}_{g}_B.npz')
        fast,audit,ids,w,q,*_=compiled(e,g)
        obj,intv=mix(q)
        for sc in S:
            for i in range(len(intv)):timing(e,i,sc,fast,audit,obj,intv,mat,series,tape)
        factorial(e,g,fast,audit,obj,intv,mat,rows,pieces)
        if m=='TR':
            for j in G[1:]:group(e,j,intv,halves,diag)
        print(m,flush=True)
    daily=put(tape,'giorni',True);put(series,'episodi',True);put(rows,'combinazioni');put(pieces,'attriti')
    a=put(halves,'dettagli_meta',True);b=put(diag,'calendari',True)
    put(b.drop(columns='gruppo').agg(['min','median','mean','max']).reset_index().rename(columns={'index':'misura'}),'copertura')
    put(a.groupby(['scenario','episodio'],as_index=False,sort=False).agg(identici=('identico','sum'),presenti=('comuni',lambda x:(x>0).sum()),favorevoli=('effetto',lambda x:(x>1.e-8).sum()),media_pb=('effetto','mean'),mediana_pb=('effetto','median'),media_22=('ord22','mean'),media_13=('forti','mean')),'incrocio')
    p=pd.DataFrame(series);put(p[(p.area=='TR')&(p.episodio==4)],'quarto')
    put(p.groupby(['area','scenario','fase'],as_index=False).agg(episodi=('episodio','size'),positivi=('effetto_pb',lambda x:(x>1.e-8).sum()),
            media_pb=('effetto_pb','mean'),mediana_pb=('effetto_pb','median'),strumenti=('strumenti_pb','mean'),scarto=('scarto_pb','mean'),spese=('spese_pb','mean')),'fasi')
if __name__=='__main__':main()
