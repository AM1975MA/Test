"""Motore alternativo compilato. Saldi e ordini sottoposti allo stesso audit esterno."""
from conti import *
import ctypes as ct
from inspect import getclosurevars
def compiled(e,g):
    ids,w,q,sim,audit,h,end=ctx(e,g)
    ctxs=getclosurevars(sim).nonlocals
    n,N=e['op'].shape;bm=int(e['bm'])
    f=ct.CDLL(str((P/'rapido.so').resolve())).run
    f.argtypes=[ct.c_int]*4+[ct.c_double]*4+[ct.c_void_p]*23;f.restype=ct.c_int
    if 'cmp' not in e:
        ar=[np.ascontiguousarray(e[k],np.uint8 if k=='ok' else float) for k in ('op','lo','pc','ok','conf','med','div','vol','gap','ud1','uneg','recovery','cooldown_rule')]
        assert all(x.shape==(n,N) for x in ar[:4]+ar[5:9]) and ar[4].shape==(n-2,N) and all(x.shape==(n,) for x in ar[9:])
        e['cmp']=ar
    inp=e['cmp']+[np.ascontiguousarray(ids,'i'),np.ascontiguousarray(w,float)]+[np.ascontiguousarray(ctxs[k][:,:N] if k=='dist' else ctxs[k],float) for k in ('mode','dist','cp','shock')]
    assert [a.shape for a in inp[-6:]]==[(n,2),(n,2),(n,),(n,N),(n,),(n,)]
    def fast(sc,quote=q,band=.01):
        lag,frac,bp,slip=S[sc];y=np.zeros(n);o=np.empty((16*n,6));cnt=np.zeros(n)
        assert quote.shape==(n,2) and quote.dtype==float
        ar=inp+[np.ascontiguousarray(quote),y,o,cnt]
        assert len(ar)==23
        args=[a.ctypes.data for a in ar]
        f.argtypes=[ct.c_int]*4+[ct.c_double]*4+[ct.c_void_p]*len(args)
        t=f(n,N,bm,lag,frac,bp/10000.,slip/10000.,band,*args)
        assert 0<=t<16*n
        out=np.empty(t,dtype=simtype)
        for j,k in enumerate(out.dtype.names):out[k]=o[:t,j]
        return y,out,cnt
    simtype=load(file(e,g))['c1o'].dtype
    return fast,audit,ids,w,q,h,end
def verify(y,o,ref,tr):
    np.testing.assert_array_equal(o,tr)
    np.testing.assert_allclose(y,ref,rtol=0,atol=2.e-8)
def standalone(e,g):
    start=time.time();fn=file(e,g,'conto')
    base=load(file(e,g));fast,audit,ids,w,q,h,end=compiled(e,g)
    gates,info=learn(e,g,ids,w,q,h,base)
    mat={};checks=[]
    for k in names:
        adj=q if k in 'CZ' else adjust(q,h,end,gates[k])
        if k in gates:info['gate_'+k]=gates[k]
        for sc in S:
            tok=sc+k
            y,o,c=fast(sc,adj,.05 if k=='C' else .01)
            if k=='Z':verify(y,o,base[sc],base[sc+'o'])
            v=audit(sc,y,o,adj)
            mat[tok]=y;mat[tok+'o']=o
            mat['check_'+tok]=[v[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')]
    compared=0
    if fn.exists():
        from zipfile import BadZipFile
        for trial in range(20):
            try:load(fn);break
            except BadZipFile:time.sleep(.4)
        a=load(fn)
        for k in names:
            for sc in S:
                t=sc+k
                verify(mat[t],mat[t+'o'],a[t],a[t+'o']);compared+=1
    else:
        temp=P/('temp_'+e['m']+'_'+g+'.npz')
        np.savez(temp,**info,**mat);temp.replace(fn)
    print(e['m'],g,'confrontati',compared,round(time.time()-start,2),flush=True)
if __name__=='__main__':
    for m in ['TR','USA','EU']:
        e=area(m);market(e)
        for g in sys.argv[1:] or ['FULL']+G[:0:-1]:
            while not file(e,g).exists():time.sleep(2)
            standalone(e,g)
