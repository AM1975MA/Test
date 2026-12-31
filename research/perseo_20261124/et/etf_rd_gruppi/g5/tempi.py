"""G5B. Ritardi separati del piano dei nomi e della quota indice."""
from risultati import *
DELAYS=(5,21)
NAMES=['Z']+[k+str(d) for d in DELAYS for k in ('N','Q','NQ','M')]
def programs(ids,w,q,ok):
    n=len(w);i=np.arange(n);ns=ok.shape[1];mass=w.sum(1)
    ext=np.column_stack([ids,ids]);wo=np.column_stack([w,np.zeros_like(w)])
    plans={'Z':(ext,wo,q)};diag=[]
    for d in DELAYS:
        p=np.maximum(i-d,0);prev=ids[p].copy();wp=w[p].copy();qq=q[p].copy()
        qq[:d]=q[:d]
        bad=((wp>0)&~ok[np.maximum(0,i-1)[:,None],np.minimum(prev,ns-1)]).any(1)
        valid=(i>=d)&(mass>0)&(mass[p]>0)&~bad
        wp[valid]*=(mass[valid]/mass[p[valid]])[:,None]
        prev[~valid]=ids[~valid];wp[~valid]=w[~valid]
        np.testing.assert_allclose(wp.sum(1),mass,rtol=0,atol=2e-15)
        assert not ((prev>=ns)&(wp>0)).any()
        r=np.column_stack([prev,prev]);val=np.column_stack([wp,np.zeros_like(wp)])
        j=np.column_stack([ids,prev]);mx=.5*np.column_stack([w,wp])
        alone=(prev[:,:,None]==ids[:,None,:])&(wp[:,:,None]>0)&(w[:,None,:]>0)
        overlap=(np.minimum(wp[:,:,None],w[:,None,:])*alone).sum((1,2))
        np.testing.assert_array_less(overlap,mass+1.e-10)
        diff=(mass-overlap>1.e-10);dq=(np.abs(q-qq)>1.e-10).any(1)
        diag.append(dict(ritardo=d,sedute=n,assenze=(bad&(i>=d)).sum(),variano_nomi_pesi=diff.sum(),varia_indice=dq.sum(),entrambi=(diff&dq).sum(),sovrapposizione_media=100*overlap[mass>0].mean()))
        p=str(d)
        plans['N'+p]=(r,val,q);plans['Q'+p]=(ext,wo,qq);plans['NQ'+p]=(r,val,qq);plans['M'+p]=(j,mx,q)
    return plans,diag
def simulate(e,g,engine,second,chk,diag):
    m=e['m'];full=g=='FULL';mo=e['mo']
    fast,audit,ids,w,q,h,end=engine(e,g);arg=getclosurevars(fast).nonlocals['inp']
    b=getclosurevars(audit).nonlocals
    plans,info=programs(ids,w,q,e['ok'])
    for row in info:diag.append(dict(area=m,gruppo=g,**row))
    if full:
        for i in [24,36,48,60,72]:
            k=mo[i];u=programs(ids[:k],w[:k],q[:k],e['ok'][:k])[0]
            for t in NAMES:
                for x,v in zip(u[t],plans[t]):np.testing.assert_array_equal(x,v[:k])
    a={}
    for tag in NAMES:
        jj,ww,qq=plans[tag];arg[13]=np.ascontiguousarray(jj,'i');arg[14]=np.ascontiguousarray(ww,float)
        for sc,(lag,frac,bp,slip) in S.items():
            y,o,c=fast(sc,np.ascontiguousarray(qq))
            if tag=='Z':verify(y,o,e['ref'][key(g,sc,'Z')],e['orders'][key(g,sc,'Z')])
            if full:
                yy,oo,*_=second(m,jj,ww,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(y)-1,lag=lag,volume=frac,bp=bp,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']))
                verify(y,o,yy,oo)
            u=verifica.conto(e,sc,0,jj,ww,qq,b['br'],b['cp'],b['dist'],y,o)
            chk.append(dict(area=m,gruppo=g,regola=tag,scenario=sc,secondo=int(full),**{x:u[x] for x in ['saldi','ordini','errore_max','cassa_min','margine_min','max_titoli','oltre_due']}))
            a[sc+tag]=y;a[sc+tag+'o']=o
    np.savez(T/f'{m}_{g}_G5B.npz',**a)
    print(m,g,flush=True)
def main():
    engine=factory5();chk=[];diag=[]
    for m in AREAS:
        e=area(m);market(e);second=check_engine(e)
        for g in G:simulate(e,g,engine,second,chk,diag)
    c=write5(chk,'auditB_completo',True)
    p=write5(diag,'variazioni_tutte',True)
    write5(p[p.gruppo=='FULL'],'variazioni')
    assert len(c)==93*9*4
    write5(c.groupby(['area','regola'],as_index=False).agg(conti=('scenario','size'),saldi=('saldi','sum'),righe=('ordini','sum'),errore=('errore_max','max'),cassa=('cassa_min','min'),margine=('margine_min','min'),repliche=('secondo','sum')),'auditB')
if __name__=='__main__':main()
