"""G6D. Attribuire al livello originario X o all'incremento deciso da F13."""
from simula import *
from pesi import effect
TAGS_O=['Z','I150']+['O'+str(i) for i in range(1,7)]+['B']
def origin(e,g,q):
    p=e['pp'];x=p[g+'_X_q'];y=p[g+'_Y_q']
    dd=e['decisions'];f=dd[dd.gruppo==g].sort_values('t')
    assert len(f)==82
    # Controllo retrospettivo esterno. Le decisioni in split usano i soli pesi correnti.
    h=np.arange(len(q));j=(np.searchsorted(e['mo'],h,side='right')-1).clip(0,81)
    for k,target in [('h1',y),('h21',q)]:
        end=f[k].to_numpy()[j];flag=f.C.to_numpy()[j].astype(bool)
        use=(x.sum(1)==1)&(x[:,1]<.75)&flag&((end<0)|(h<end))
        np.testing.assert_array_equal(x+use[:,None]*np.array([-.25,.25]),target)
    return x,y
def split(x,y,q):
    I=eplans(q)['I150'];first=q[:,1]==.25
    bits=np.where(first,np.where(x[:,1]==.25,1,np.where(y[:,1]==.25,2,4)),0)
    active=np.column_stack([q.sum(1),np.zeros(len(q))])
    obj=dict(Z=q)
    for i,tag in enumerate(TAGS_O[1:]):obj[tag]=np.where(((bits&i)>0)[:,None],active,I)
    sel=bits==1;start=np.flatnonzero(sel&~np.r_[False,sel[:-1]])
    end=np.flatnonzero(sel&~np.r_[sel[1:],False])+1
    return obj,np.c_[start,end,np.zeros(len(start),int)],bits
def runO(e,g):
    m=e['m'];full=g=='FULL';fast,audit,ids,w,q,h,end=compiled(e,g)
    x0,y0=origin(e,g,q);obj,intv,bits=split(x0,y0,q);mo=e['mo']
    b=getclosurevars(audit).nonlocals
    ref=load(D6/f'{m}_{g}_B.npz');mat=dict(episodi=intv,bits=bits);checks=[]
    if full:
        for i in [24,36,48,60,72]:
            k=mo[i];u,_,_=split(x0[:k],y0[:k],q[:k])
            for t in obj:np.testing.assert_array_equal(u[t],obj[t][:k])
    for sc,(lag,frac,bp,slip) in S.items():
        def py(qq,fee,rate):
            return e['sim'](m,ids,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(q)-1,lag=lag,volume=frac,bp=rate,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']),fisso=fee)[:2]
        for tag in TAGS_O:
            qq=obj[tag];y,o,_=fast(sc,qq);tok=sc+tag
            idx=dict(Z='Z',I150='I150',B='B')
            if tag in idx:
                prefix=sc+idx[tag];verify(y,o,ref[prefix],ref[prefix+'o'])
            v=audit(sc,y,o,qq)
            checks.append([v[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')])
            mat[tok]=y;mat[tok+'o']=o
            if full:
                verify(y,o,*py(qq,1,bp));y0,o0=py(qq,0,0)
                assert not o0['fee'].any() and inventory(e,y0,o0)['cash'].min()>=-1.e-7
                mat[tok+'free']=y0;mat[tok+'freeo']=o0
        if not full:continue
        def minus(idx):
            q0=obj['O1'].copy()
            for i in idx:
                t,d,_=intv[i];q0[t:d]=obj['I150'][t:d]
            y,o,_=fast(sc,q0);audit(sc,y,o,q0)
            return y,o
        z=mat[sc+'O1'];base=monthly(z,mo)
        tmp=[]
        for i,(t,d,up) in enumerate(intv):
            y,o=minus([i]);dx=base-monthly(y,mo)
            k=t+lag+10
            tmp.append([i,dx[MASK['ord22']].sum(),dx.sum(),dx[MASK['forti']].sum(),np.log(z[k]/y[k]) if k<len(y) else np.nan])
        r=np.array(tmp).reshape(-1,5);mat[sc+'ab']=r
        for c in [1,2]:
            j=np.argsort(-r[:,c],kind='stable')
            excl=r[j[r[j,c]>1.e-12][:3],0].astype(int)
            y,o=minus(excl)
            k=sc+str(c);mat[k+'cut']=excl;mat[k+'meno']=y;mat[k+'menoo']=o
    np.savez(D6/f'{m}_{g}_O.npz',check=np.array(checks),**mat)
if __name__=='__main__':
    t=time.time()
    for m in AREAS:
        e=area(m);e['decisions']=pd.read_csv('g6priv/sim13r/'+m+'_decisioni.csv')
        for g in G:
            if not (D6/f'{m}_{g}_O.npz').exists():runO(e,g)
            print(m,g,round(time.time()-t,1),flush=True)
