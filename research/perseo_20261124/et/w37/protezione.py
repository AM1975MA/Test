"""W37B. Effetto sul minimo del conto e selezione economica, solo revisioni mature."""
from portafogli import *
# Stessa stima W37. Si conservano anche i cinque candidati interni per verificarne le decisioni.
code=inspect.getsource(work).replace('def work(', 'def candidati(').replace('return sel,th,np.array(log)','return fore,sel,th,np.array(log)')
exec(code)
def trainB(a,wt,mo,y,aux):
    ix=a['ix'];N=len(ix);X,ok,teo=input_x(a,wt)
    flags=np.zeros((2,2,2,N,2),dtype=bool)
    stats=[]
    for u in range(2):
        util=y[:,:,1] if u==0 else y[:,:,1]+.5*aux[:,:,2]
        Y=np.repeat(util[:,:,None],3,axis=-1)
        fore,sel,th,log=candidati(X,ok,teo,ix,mo,Y)
        if not u:orig=sel[:,:,2,1].copy()
        idx=np.flatnonzero(np.isfinite(sel[:,:,2,1]).any(1))
        for r in range(2):
            hurdle=th[:,1,None,None] if r else 5.
            gate=fore[:,:,:,1]>hurdle
            flags[u,0,r]=sel[:,:,2,1]>(th[:,1,None] if r else 5.)
            for row in log:
                start=int(row[0]);finish=mo[mo.searchsorted(start)+1]
                observed=idx[ix[idx]+13<=start][-52:]
                choice=1
                if len(observed)>=13:
                    obs=util[observed];valid=ok[observed]
                    assert np.isfinite(obs[valid]).all()
                    rewards=(np.where(gate[observed],obs[:,:,None],0.).sum(1)/valid.sum(1,keepdims=True)).mean(0)
                    choice=int(rewards.argmax()) if rewards.max()>0. else 4
                at=(ix>=start)&(ix<finish)
                flags[u,1,r,at]=gate[at,:,choice]
                stats.append([u,r,start,int(row[1]),int(row[4]),choice,len(observed)])
    return flags,np.array(stats),orig
# Spazio di controllo. ATTIVO, obiettivo N/U, selettore MSE/valore, soglia 5/variabile, frazione 25/50/100.
K=[(j,on,u,c,r,t) for j in range(len(contesti)) for on in (0,1) for u in (0,1) for c in (0,1) for r in (0,1) for t in (1,0,2) if on or (u==c==r==0 and t==1)]
F=np.array([(*contesti[j],on,u,c,r,t) for j,on,u,c,r,t in K])
def findb(arr):
    return K.index(tuple([contesti.index(tuple(arr[:3]))]+list(arr[3:])))
def solve_B():
    masks={'LIBERA_B':np.arange(len(K))};transfers={}
    for key,j,other,val0 in [('minimo',4,5,0),('minimo_econ',4,5,1),('valore',5,4,0),('valore_minimo',5,4,1)]:
        for i in [0,1]:
            masks[key+'_'+str(i)]=np.flatnonzero((F[:,3]==1)&(F[:,j]==i)&(F[:,other]==val0))
        v=np.full(len(K),-1)
        for i in masks[key+'_0']:
            x=F[i].copy();x[j]=1
            v[i]=findb(x)
            assert v[i] in masks[key+'_1']
        transfers[key+'_T']=v
    return masks,transfers
armB,trB=solve_B();namesB=list(armB)+list(trB)
# Stessa selezione su 24–36 mesi, istanziata sulla griglia B.
ctx=dict(globals(),arms=armB,trans=trB,adaptive=namesB,config=K,cfg=F)
exec(inspect.getsource(scegli)+'\n'+inspect.getsource(stitch),ctx)
selectB=ctx['scegli'];buildB=ctx['stitch']
fixedB={('U' if u else 'N')+('_ECON' if c else '_MSE')+('_D' if r else '_5'):K.index((8,1,u,c,r,1)) for u,c,r in itertools.product(range(2),repeat=3)}
def trialB(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates']);ix=a['ix']
    with np.load(Q/f'effetti_{g}_{m}.npz') as ar:
        Y=ar['y'];aux=ar['aux'];refs=ar['base']
    with np.load(Q/f'prev_{g}_{m}.npz') as ar:prior=ar['prev'][:,:,: ,2,1]
    cut=mo[48];n=sum(ix<cut);sub={k:v[:n] for k,v in a.items()}
    flags=[];logs=[]
    for j,(bi,st,e) in enumerate(contesti):
        wt=b[bi][1][ix]
        fl,log,orig=trainB(a,wt,mo,Y[j],aux[j])
        np.testing.assert_equal(orig,prior[j])
        yy=Y[j,:n].copy();dd=aux[j,:n].copy();yy[ix[:n]+8>=cut]=np.nan;dd[ix[:n]+8>=cut]=np.nan
        ff,ll,_=trainB(sub,wt[:n],mo[:49],yy,dd)
        np.testing.assert_equal(ff,fl[:,:,:,:n]);np.testing.assert_equal(ll,log[log[:,2]<cut])
        flags.append(fl);logs.append(np.column_stack([np.full(len(log),j),log]))
    book=[];cache={};vv=[];error=0.
    ri=ix.searchsorted(np.arange(end),'right')-1;valid=(np.arange(end)-ix[ri])[:,None]<5
    def acct(pl,sw):
        nonlocal error
        uid=hashlib.sha256(b''.join(x[:end].tobytes() for x in [pl[1],pl[6],pl[7],sw])).digest()
        if uid not in cache:
            cache[uid]=evalua(m,pl,end,sw,z['keep'])
            error=max(error,cache[uid][-1])
        return cache[uid]
    for j,on,u,c,r,t in K:
        pl=piano(b,stop,contesti[j]);book.append(pl)
        if on:pl[1][:end]*=1.-sizes[t]*(valid&flags[j][u,c,r,ri])
        v=acct(pl,np.full(end,contesti[j][2]))[0]
        if not on:np.testing.assert_equal(v,refs[j])
        vv.append(v)
    V=np.stack(vv);picks,sc,last=selectB(V,mo,days)
    pp,ss,ll=selectB(V[:,:cut+1],mo[:49],days[:cut+1])
    for x,y in [(picks[:,:48],pp),(sc[:48],ss),(last[:48],ll)]:np.testing.assert_equal(x,y)
    rows=[];allv=[];local=[];ninternal=len(cache)
    def keep(k,pl,e):
        v,f,lim,er=acct(pl,e)
        d=tuple(np.pad(x[:cut],[(0,len(x)-cut)]+[(0,0)]*(x.ndim-1)) for x in pl)
        vx,fx,*_=evalua(m,d,cut,e[:cut],z['keep'])
        assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
        rows.append(w.record(m,g,k,'cap_rit',f,v,lim,w.exposure(m,v,f),days))
        allv.append(v)
    for k,i in fixedB.items():
        keep(k,book[i],np.zeros(end,dtype=int))
        j,on,u,c,r,t=K[i]
        y=Y[j,:,:,1];d=aux[j,:,:,2]
        sel=flags[j][u,c,r]&np.isfinite(y)
        local.append([m,g,k,int(sel.sum()),int((y[sel]>1.e-8).sum()),int((d[sel]>1.e-8).sum()),y[sel].sum(),d[sel].sum(),int(((y[sel]<0)&(d[sel]>0)).sum())])
    for i,k in enumerate(namesB):
        pl,e=buildB(book,mo,picks[i],end)
        keep(k,pl,e)
    np.savez_compressed(Q/f'prot_{g}_{m}.npz',v=np.stack(allv),nomi=[x['metodo'] for x in rows],scelte=picks,last=last,flags=np.stack(flags),log=np.concatenate(logs).astype('i2'),score=sc)
    stats=[m,g,len(K),ninternal,len(cache),len(allv),error]
    print(*stats,flush=True)
    return rows,local,stats
if __name__=='__main__':
    a,b,c=zip(*batch(trialB))
    if not sys.argv[1:]:
        salva('configurazioniB',F,'base stop rinvio attivo obiettivo selettore soglia taglio'.split())
        salva('controlliB',c,'area gruppo candidati interni_distinti distinti rami erroreNAV'.split())
        out=pd.DataFrame(sum(a,[]))
        out.to_csv(Q/'universiB.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        salva('cataloghiB',out[out.gruppo=='FULL'].drop(columns=['impronta']))
        salva('proposteB',sum(b,[]),'area gruppo metodo casi favorevoli minimo_migliore somma_N_pb somma_P_pb rinuncia_per_protezione'.split())
