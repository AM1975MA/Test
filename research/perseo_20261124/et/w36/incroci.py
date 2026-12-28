"""W36C. Solo esiti antecedenti al mese di distacco, conti esterni continui."""
from supplemento import *
import inspect,itertools
# Identico riempimento di W36. Al momento del segnale h si decide se applicare il rinvio.
src=inspect.getsource(engine).replace("def engine(","def adattivo(").replace("if wanted>0:", "if wanted>0 and (dist.rinvio[h] or j in deferred):")
exec(src)
flex=adattivo(2)
def esegui(m,pl,end,switch,keep):
    ids,wt,mode,br,cp,shock=pl[:6]
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
    dist.rinvio=switch
    v,f,lim=flex(m,ids,wt,mode,dist,cp,0,end,1,15,10,1,.10,shock)
    er=CAP.check(m,0,end,v,f,dist,1,15,10,.1)
    assert keep[f['id']].all() and (v>0).all() and er<1.e-7
    return v,f,lim,er
# b = base, s = stop, a = azione, t = coda, p = recupero, h = soglia (0 fissa,1 dinamica,2 dinamica calibrata), c = coppia, e = esecuzione
conf=[(b,s,a,t,p,h,c,e) for b,s,a,t,p,h,c,e in itertools.product(range(3),range(2),range(2),range(2),range(2),range(3),range(2),range(2)) if a or (h==t==p==0)]
factors=np.array(conf)
assert len(conf)==312
def make(basepl,a,co,end):
    ix=a['ix'];r=ix.searchsorted(np.arange(end),'right')-1
    age=np.arange(end)-ix[r];w=basepl[1][:end];ids=basepl[0][ix]
    L,N,M=a['pred'].transpose(1,0,2,3);V=(L+N)*.5
    ok=np.isfinite(L[:,:,1])&(w[ix]>0);u=a['aux']
    T=a['quant'].copy();TC=T.copy()
    for i in range(4):
        y=T[:,:,3*i:3*i+3];mid=y[:,:,1:2]
        TC[:,:,3*i:3*i+3]=mid+(y-mid)*np.where(co['pick'][:,i,0],co['mul'][:,i],1.)[:,None,None]
    prior=np.zeros_like(ok)
    prior[1:]=((ids[1:,:,None]==ids[:-1,None,:])&(V[:-1,None,:,13]>0)).any(2)
    normal=M[:,:,9]-V[:,:,9].clip(0,1)
    calibrated=np.where(co['pick'][:,1,1,None],(co['cond'][:,1]-co['prob'][:,1])[:,None],normal)
    pair=modelli(basepl,a,end)[0]['COPPIA'][1][:end]
    out={(0,0,0,0,0):w,(0,0,0,0,1):pair}
    for t,p,h in itertools.product(range(2),range(2),range(3)):
        q=TC if t else T;spread=TC if h==2 else T
        scoreq=np.mean(a['nullq'][:,None,::3]-q[:,:,::3],axis=2)
        pen=.2*(V[:,:,5]-M[:,:,5])+.10*scoreq
        pen+=np.where(u[:,:,0]<=np.log(.97),.01*(calibrated if p else normal),0.)
        vals=V[:,:,12:]+pen[:,:,None]*np.array([.5,1.,.3,.4])-np.array([0,.001,0,.0005])
        extra=.0005+.02*(spread[:,:,5]-spread[:,:,3])+np.minimum(.003,.0015*47500/np.maximum(np.nan_to_num(u[:,:,1]),1.))
        vals-=(extra+.001*(~prior))[:,:,None] if h else .002
        v=np.where(ok&(vals.max(2)>0),1+np.argmax(vals,2),0)[r]
        f=np.select([v==1,v==2,(v==3)&(age[:,None]>=2),(v==4)&(age[:,None]<2)],[.5,0.,.5,0.],1.)
        w1=w*np.where((age<5)[:,None],f,1.)
        out[1,t,p,h,0]=w1
        out[1,t,p,h,1]=np.minimum(pair,w1)
    return out
questions={
 'coda':({'a':1,'t':0},{'t':1}), 'ampiezza':({'a':1,'h':1},{'h':2}),
 'recupero':({'a':1,'p':0},{'p':1}),
 'tre':({'a':1,'t':0,'p':0,'h':1},{'t':1,'p':1,'h':2}),
 'tre_libera':({'a':1,'t':0,'p':0,'h':[0,1]},{'t':1,'p':1,'h':[0,2]}),
 'rinvio':({'e':0},{'e':1}),'coppia':({'c':0},{'c':1}),'stop':({'s':0},{'s':1}),
 'azioni':({'a':0},{'a':1}),'soglia':({'a':1,'h':0},{'h':[1,2]}),
 'tempi':({'b':0},{'b':1}),'relativa':({'b':1},{'b':2})}
def constrained(spec):
    return np.flatnonzero(np.logical_and.reduce([np.isin(factors[:,'bsatphce'.index(k)],v) for k,v in spec.items()]))
def masks():
    out={'libera':np.arange(len(conf))};trans={}
    for k,(cond,delta) in questions.items():
        out[k+'_0']=constrained(cond);out[k+'_1']=constrained({**cond,**delta})
        rep=np.full(len(conf),-1)
        for i in out[k+'_0']:
            x=list(conf[i])
            for nm,val in delta.items():
                j='bsatphce'.index(nm)
                x[j]=(0 if k=='tre_libera' and x[j]==0 else val[-1] if k=='tre_libera' else 1) if isinstance(val,list) else val
            rep[i]=conf.index(tuple(x))
            assert rep[i] in out[k+'_1']
        trans[k+'_T']=rep
    return out,trans
arms,trans=masks();labels=list(arms)+list(trans)
def scegli(V,mo,days):
    picks=[];sc=[];ends=[]
    for j,start in enumerate(mo[:-1]):
        val=np.zeros(len(conf));stop=-1
        if j>=25:
            stop=mo[j-1];start0=mo[max(0,j-1-36)]
            assert 18<=start-stop and stop>start0
            stats=metric(V[:,start0:stop+1],days[start0:stop+1])
            val=np.clip(stats['Calmar'],-5.,5.)+.5*np.clip(stats['Sortino'],-5.,5.)
        cand={k:ix[val[ix].argmax()] for k,ix in arms.items()}
        for k,r in trans.items():cand[k]=r[cand[k[:-1]+'0']]
        picks.append([cand[k] for k in labels]);sc.append(val);ends.append(stop)
    return np.array(picks).T,np.array(sc),np.array(ends)
def built(b,stop,books,mo,choice,end):
    daily=choice[mo.searchsorted(np.arange(end),'right')-1]
    pl=[x[:end+1].copy() for x in b[0]]
    for i in np.unique(daily):
        day=np.flatnonzero(daily==i)
        ba,s,a,t,p,h,c,e=conf[i]
        pl[1][day]=books[ba][a,t,p,h,c][day]
        pl[6][day]=(stop if s else b[ba][6])[day]
        pl[7][day]=b[ba][7][day]
    return tuple(pl),factors[daily,-1]
def static(n,**kw):
    d=dict(b=2,s=0,a=1,t=0,p=0,h=1,c=0,e=0)
    if n=='rinvio':d.update(a=0,h=0)
    if n in ['tempi','relativa']:d.update(h=0,a=0,b=0 if n=='tempi' else 1)
    if n=='azioni':d.update(h=0,a=0)
    if n=='soglia':d.update(h=0)
    d.update(kw)
    return conf.index(tuple(d.values()))
def pair(n):
    v=static(n)
    if n=='azioni':return v,static(n,a=1,h=1)
    i=trans[n+'_T'][v];assert i>=0
    return v,i
def measure(v,days,cut):
    return np.array([list(metric(v[...,x:],days[x:]).values()) for x in [0,cut]]).transpose(2,0,1)
def singlec(job):
    g,m=job;z,a,book,ac,mc,cv,cf=setup(g,m)
    mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates']);L,ap=bank[m]
    cut=mo[48];jj=a['ix']<cut
    sub={k:y[jj] for k,y in a.items()}
    z2,d,fer,state,dist=old.mot.setup(g,m)
    stop=old.liq.R.proposte(z2,d,fer,state,dist,end)[0]['STOP'][6]
    b=[book[k] for k in ['BP','TEMPI','RELATIVA']]
    books=[];tiny=[]
    for j,pl in enumerate(b):
        for i in [0,2,3,4,5,6]:np.testing.assert_equal(b[0][i],pl[i])
        co,_=calibra(z,a,pl[1],L,ap,end,False)
        small,_=calibra(z,sub,pl[1][:cut],L[:cut+63],ap[:cut],cut,False)
        for k in small:
            if k!='log':np.testing.assert_equal(small[k],co[k][jj])
        books.append(make(pl,a,co,end))
        tiny.append(make(tuple(x[:cut+1] for x in pl),sub,small,cut))
        for k,w in books[-1].items():np.testing.assert_equal(w[:cut],tiny[-1][k])
    with np.load(Q/f'cal_{g}_{m}.npz') as ar:
        w=ar['pesi'];control=ar['v3']
        for k,i in [((1,1,1,2,0),2),((1,1,1,2,1),4),((1,1,0,2,0),0),((1,0,1,1,0),1)]:np.testing.assert_equal(books[2][k],w[i])
    for key,c in [('INSIEME',1),('MEDIA_D',0)]:np.testing.assert_equal(books[2][1,0,0,1,c],book[key][1][:end])
    def key(pl,e):
        return tuple(x[:end].tobytes() for x in (pl[1],pl[6],pl[7],e))
    sims={};vv=[];err=0.
    for i,cfg in enumerate(conf):
        ba,s,act,t,p,h,c,e=cfg
        pl=list(b[ba]);pl[1]=pl[1].copy();pl[1][:end]=books[ba][act,t,p,h,c]
        if s:pl[6]=stop
        sw=np.full(end,e,dtype=int);code=key(pl,sw)
        if code not in sims:
            v,f,lim,er=esegui(m,pl,end,sw,z['keep']);sims[code]=v
            err=max(err,er)
        vv.append(sims[code])
    V=np.array(vv)
    with np.load(Q/f'run_{g}_{m}.npz') as ar:
        ids=[conf.index((i,0,0,0,0,0,0,0)) for i in range(3)]+[static('coda'),static('coda',c=1)]
        np.testing.assert_equal(V[ids],ar['v3'][ar['r3'][[0,1,2,names.index('MEDIA_D'),names.index('INSIEME')]]])
        np.testing.assert_equal(V[[static('coda',c=1,e=1),static('rinvio',e=1)]],ar['v5'][ar['r5']])
    np.testing.assert_equal(V[[static('coda',t=1,h=2),static('coda',p=1),static('coda',t=1,p=1,h=2),static('coda',t=1,p=1,h=2,c=1)]],control[[0,1,2,4]])
    picks,scores,last=scegli(V,mo,days)
    pp,ss,ll=scegli(V[:,:cut+1],mo[:49],days[:cut+1])
    for x,y in [(picks[:,:48],pp),(scores[:48],ss),(last[:48],ll)]:np.testing.assert_equal(x,y)
    ext=[];orders=[];counts=[];pref=0;hsh=[]
    for i,lab in enumerate(labels):
        pl,e=built(b,stop,books,mo,picks[i],end)
        pl2,e2=built(b,stop,tiny,mo[:49],pp[i],cut)
        for x,y in zip(pl,pl2):np.testing.assert_equal(x[:cut],y[:cut])
        np.testing.assert_equal(e[:cut],e2)
        v,f,lim,er=esegui(m,pl,end,e,z['keep']);err=max(err,er)
        pl2=tuple(np.pad(x,[(0,end-cut)]+[(0,0)]*(x.ndim-1)) for x in pl2)
        sv,sf,_,_=esegui(m,pl2,cut,e2,z['keep'])
        np.testing.assert_array_equal(v[:cut+1],sv)
        np.testing.assert_array_equal(f[f['day']<cut],sf);pref+=1
        ext.append(v);orders.append(f);counts.append(len(f));hsh.append(hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest())
    # Esiti dei soli piani di controllo a scelta fissa e di tutti i piani ricalcolati.
    fish={};vfix=[]
    for n in questions:
        for i in pair(n):
            if i not in fish:fish[i]=len(fish);vfix.append(V[i])
    ext=np.stack(ext);vv0=np.stack(vfix)
    data=dict(choices=picks,score=scores,last=last,metodi=labels,v=ext,n=counts,hash=hsh,fix=vv0,ind=list(fish))
    if g=='FULL':data.update(ordini=np.concatenate(orders),lim=np.cumsum([0]+counts))
    np.savez_compressed(Q/f'rami_{g}_{m}.npz',**data)
    rows=[];meas=measure(ext,days,mo[25]);mf=measure(vv0,days,mo[25])
    for n in questions:
        i,j=pair(n);control,transfer,adaptive=[labels.index(n+'_'+a) for a in ['0','T','1']]
        for order,method in enumerate(['fisso0','fisso1','base','trasferito','rivalutato']):
            d=[mf[fish[i]],mf[fish[j]],meas[control],meas[transfer],meas[adaptive]][order]
            for t,period in enumerate(['intero','dopo25']):rows.append([m,g,n,method,period,*d[t]])
    for t,period in enumerate(['intero','dopo25']):rows.append([m,g,'scelta','libera',period,*meas[0,t]])
    print(g,m,len(sims),pref,round(err,10),flush=True)
    return rows,[m,g,len(sims),len(labels),pref,err,int(np.sum(counts)),int(np.min(mo[25:-1]-last[25:]))]
if __name__=='__main__':
    old.mot.mot.s.setup_market()
    bank={m:prev.loadmarket(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        a,b=zip(*pool.map(singlec,[(g,m) for g in (sys.argv[1:] or gruppi) for m in aree],chunksize=1))
    if not sys.argv[1:]:
        data=pd.DataFrame(sum(a,[]),columns='area gruppo domanda variante periodo CAGR maxDD Calmar Sortino'.split())
        data.to_csv(Q/'universiC.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        salva('verificheC',b,'area gruppo interni_distinti rami prefissi erroreNAV ordini distacco_minimo'.split())
        salva('configurazioni',conf,'base stop azione coda recupero soglia coppia rinvio'.split())
