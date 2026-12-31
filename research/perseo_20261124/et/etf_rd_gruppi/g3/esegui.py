"""G3E. Incrocio di attriti e una seduta di attesa su cambi attivi."""
from rapido import *
import inspect,itertools,subprocess
from bilancio import measures,periods,write,monthly,perf
def build():
    def replace(src,a,b):
        assert src.count(a)==1,a
        return src.replace(a,b)
    s=Path('g3/rapido.cpp').read_text()
    for a,b in [('double band,','double band,double fixed,'),('budget-requests.size()','budget-fixed*requests.size()'),('budget-=1+','budget-=fixed+'),('c[j]+(!qty.count(j))','c[j]+fixed*(!qty.count(j))'),('fee=1.+','fee=fixed+')]:s=replace(s,a,b)
    (P/'exec.cpp').write_text(s)
    if not (P/"exec.so").exists() or (P/"exec.so").stat().st_mtime < Path("g3/rapido.cpp").stat().st_mtime:subprocess.run('g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared g3priv/exec.cpp -o g3priv/exec.so'.split(),check=True)
    s=inspect.getsource(compiled).replace('rapido.so','exec.so').replace('[ct.c_double]*4','[ct.c_double]*5')
    s=replace(s,'band=.01):','band=.01,fixed=1.):')
    s=replace(s,'band,*args','band,fixed,*args')
    s=replace(s,'return fast,audit','return fast,inp,audit')
    d=globals().copy();exec(s,d);f=d['compiled']
    v=inspect.getsource(verifica.conto)
    v=replace(v,'ritardo=int(sc[1])','ritardo=S[sc][0]')
    v=replace(v,'eventi=None):','eventi=None,fixed=1.):')
    v=replace(v,"(.0015,.001,.1) if sc[0]=='c' else (.003,.005,.01)","(S[sc][2]/10000.,S[sc][3]/10000.,S[sc][1])")
    v=replace(v,'fee-(1.+','fee-(fixed+')
    v=replace(v,'weights=1.+','weights=fixed+')
    d=vars(verifica).copy();d['S']=S;exec(v,d)
    return f,d['conto']
def conditions(full):
    z={}
    if full:
        for i in itertools.product((0,1),repeat=4):
            lag,f,c,s=i
            z['A'+''.join(map(str,i))+str(lag+1)]=(lag+1,[.1,.01][f],[15,30][c],[10,50][s],1.)
    for j in (1,2):
        for bp in ([0,5,10] if full else [5]):z['B'+str(bp)+'_'+str(j)]=(j,.1,bp,10,1.)
        z['F_'+str(j)]=(j,.1,0,10,0.)
    return z
def changes(e,ids,w,q):
    # Nessun aumento della massa rispetto ai due piani. Il vecchio mix è riscalato alla quota richiesta.
    n,N=e['op'].shape
    age=np.arange(6,n)
    gross=w.sum(1)
    pair=np.sort(np.where(w>0,ids,N),axis=1)
    switch=(pair[age]!=pair[age-1]).any(1)
    ix=age[switch&(q[age,1]==q[age-1,1])&(q[age,0]>0)&(q[age-1,0]>0)&(gross[age]>0)&(gross[age-1]>0)]
    def val(r):
        wt=w[r]/gross[r,None]
        c=ids[r].clip(0,N-1)
        ok=(((e['cnt'][ix[:,None]-1,c]-e['cnt'][ix[:,None]-6,c])==5)|(wt==0)).all(1)
        return (wt*(e['sum'][ix[:,None]-1,c]-e['sum'][ix[:,None]-6,c])).sum(1),ok
    y,b=val(ix);a,d=val(ix-1);valid=b&d
    for k,cond in dict(J=y-a>np.log1p(.003),K=np.ones(len(y),bool),Q=y-a<np.log1p(-.003)).items():
        gate=np.zeros(n,bool)
        for t in ix[valid&cond]:
            if not gate[t-1]:gate[t]=True
        t=np.where(gate)[0];id2=ids.copy();w2=w.copy()
        id2[t]=ids[t-1]
        r=np.minimum(1.,q[t,0]*gross[t]/(q[t-1,0]*gross[t-1]))*q[t-1,0]/q[t,0]
        w2[t]=w[t-1]*r[:,None]
        assert (w2[t].sum(1)<=gross[t]+1e-10).all()
        yield k,id2,w2,gate
def go(e,g,f,checker):
    t0=time.time();fn=file(e,g,'exec')
    if fn.exists():return
    fast,inp,audit,ids,w,q,h,end=f(e,g);sim=ctx(e,g)[3]
    b=inspect.getclosurevars(audit).nonlocals
    base=load(file(e,g));info={};full=g=='FULL'
    def record(tok,sc,y,o,fixed=1.,ii=ids,ww=w):
        v=checker(e,sc,0,ii,ww,q,b['br'],b['cp'],b['dist'],y,o,fixed=fixed)
        info[tok]=y;info[tok+'o']=o;info['check_'+tok]=[v[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')]
    for tok,c in conditions(full).items():
        S[tok]=c[:4];y,o,_=fast(tok,fixed=c[4])
        if c[:4] in [S[z] for z in ('c1','c2','s1','s2')] and c[4]==1:
            ref=('c' if c[1]==.1 else 's')+tok[-1]
            verify(y,o,base[ref],base[ref+'o'])
        elif full:
            yy,oo,*_=sim(tok,fisso=c[4]);verify(y,o,yy,oo)
        record(tok,tok,y,o,c[4]);del S[tok]
    for k,id2,w2,gate in changes(e,ids,w,q):
        info['gate_'+k]=gate
        inp[-6]=np.ascontiguousarray(id2,'i');inp[-5]=np.ascontiguousarray(w2,float)
        for sc in S:
            tok=sc+k;y,o,_=fast(sc)
            if full:
                # Variano solo nomi e pesi per la replica Python.
                ids0=ids.copy();w0=w.copy()
                try:
                    ids[:]=id2;w[:]=w2
                    yy,oo,*_=sim(sc);verify(y,o,yy,oo)
                finally:ids[:]=ids0;w[:]=w0
            record(tok,sc,y,o,ii=id2,ww=w2)
    temp=P/('exec_'+e['m']+'_'+g+'.npz');np.savez(temp,**info);temp.replace(fn)
    print(e['m'],g,len(h),int(info['gate_J'].sum()),round(time.time()-t0,2),flush=True)
if __name__=='__main__':
    f,ver=build()
    for m in ['TR','USA','EU']:
        e=area(m);market(e)
        for g in sys.argv[1:] or G:go(e,g,f,ver)
