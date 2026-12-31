"""G6B. Regole di livello e test con ricalcolo integrale degli episodi."""
from simula import *
from livelli import make
TAGS_B=['Z','I150','L6','A','P','T','B']
def mix(q):
    obj,_=make(q);I=obj[7];b=q[:,1];s=q.sum(1)
    first=b==.25;start=np.flatnonzero(first&~np.r_[False,first[:-1]])
    end=np.flatnonzero(first&~np.r_[first[1:],False])+1
    prev=np.maximum.accumulate(np.where(~first,np.arange(len(q)),0))
    up=first&(b[prev]==0);down=first&~up
    zero=np.column_stack([s,np.zeros_like(b)])
    def adjust(x,sel):return np.where(sel[:,None],zero,x)
    plans=dict(Z=q,I150=I,L6=obj[6],A=adjust(q,first),P=adjust(I,up),T=adjust(I,down),B=adjust(I,first))
    for k,v in plans.items():np.testing.assert_array_equal(v.sum(1),s)
    np.testing.assert_array_equal(plans['T']+plans['P'],I+plans['B'])
    return plans,np.c_[start,end,up[start].astype(int)]
def runB(e,g):
    m=e['m'];full=g=='FULL';fast,audit,ids,w,q,h,end=compiled(e,g)
    obj,intv=mix(q);mo=e['mo']
    b=getclosurevars(audit).nonlocals
    ref=load(T/f'{m}_{g}_G5F.npz');mat=dict(episodi=intv);checks=[]
    if full:
        for i in [24,36,48,60,72]:
            k=mo[i];u,_=mix(q[:k])
            for t in obj:np.testing.assert_array_equal(u[t],obj[t][:k])
    for sc,(lag,frac,bp,slip) in S.items():
        def py(qq,fee,rate):
            return e['sim'](m,ids,w,e['prev'][g+'_mode'],b['dist'],b['cp'],0,len(q)-1,lag=lag,volume=frac,bp=rate,slip=slip,intere=1,shock=e['prev'][g+'_shock'],variante='E',vincolo='J',quote=qq,bm=int(e['bm']),fisso=fee)[:2]
        for tag in TAGS_B:
            qq=obj[tag];y,o,_=fast(sc,qq);tok=sc+tag
            idx=dict(Z='0',I150='7',L6='6')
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
            q0=obj['B'].copy()
            for i in idx:
                t,d,_=intv[i];q0[t:d]=obj['I150'][t:d]
            y,o,_=fast(sc,q0);audit(sc,y,o,q0)
            return y,o
        z=mat[sc+'B'];base=monthly(z,mo)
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
    np.savez(D6/f'{m}_{g}_B.npz',check=np.array(checks),**mat)
if __name__=='__main__':
    t=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            if not (D6/f'{m}_{g}_B.npz').exists():runB(e,g)
            print(m,g,round(time.time()-t,1),flush=True)
