"""Griglia, selezione interna e conti esterni continui."""
from opportunita import *
# k = no, minimo, completo, senza A/B/T/G. t = uscita o sostituzione, uscita, sostituzione, metà o sostituzione
config=[(j,k,r,s) for j in range(12) for k in range(-1,6) for r in [5,0] for s in range(4) if k!=-1 or (r==5 and s==0)]
cfg=np.array([(*contesti[j],k,r,s) for j,k,r,s in config])
def indices(**kw):
    d=np.ones(len(config),bool)
    for k,v in kw.items():d&=np.isin(cfg[:,'bsekrt'.index(k)],v)
    return np.flatnonzero(d)
def locate(b=2,s=0,e=0,k=1,r=5,t=0):
    return config.index((contesti.index((b,s,e)),k,r,t))
fixed={'BP':locate(b=0,k=-1),'TEMPI':locate(b=1,k=-1),'RELATIVA':locate(k=-1),'REL_RINVIO':locate(k=-1,e=1),
       'VITA':locate(),'MINIMA':locate(k=0),'NO_A':locate(k=2),'NO_B':locate(k=3),'NO_T':locate(k=4),'NO_G':locate(k=5),
       'SOLO_CASSA':locate(t=1),'SOLO_CAMBIO':locate(t=2),'META_CAMBIO':locate(t=3),'ZERO':locate(r=0),
       'RISTIMA_RINVIO':locate(e=1),'VITA_BP':locate(b=0),'VITA_TEMPI':locate(b=1),'STRETTO':locate(s=1)}
ques={name:({'k':i},{'k':1}) for i,name in enumerate(['segnali','tutti','A','B','T','G']) if i!=1}
ques.update({'attiva':({'k':-1},{'k':1}),'cambio':({'k':1,'t':1},{'t':0}),'cassa':({'k':1,'t':2},{'t':0}),
      'intero':({'k':1,'t':3},{'t':0}),'soglia':({'k':1,'r':0},{'r':5}),'rinvio':({'k':1,'e':0},{'e':1}),
      'stop':({'k':1,'s':0},{'s':1}),'tempi':({'k':1,'b':0},{'b':1}),'relativa':({'k':1,'b':1},{'b':2})})
def make_masks():
    spec={'LIBERA':np.arange(len(config))}
    transfers={}
    for k,(cond,change) in ques.items():
        spec[k+'_0']=indices(**cond);spec[k+'_1']=indices(**{**cond,**change})
        im=np.full(len(config),-1)
        for ii in spec[k+'_0']:
            prm=dict(zip('bsekrt',cfg[ii]))
            im[ii]=locate(**{**prm,**change})
            assert im[ii] in spec[k+'_1']
        transfers[k+'_T']=im
    return spec,transfers
arms,trans=make_masks()
adaptive=list(arms)+list(trans)
def scegli(V,mo,days):
    picks=[];sc=[];ends=[]
    for j,start in enumerate(mo[:-1]):
        val=np.zeros(len(config));stop=-1
        if j>=25:
            stop=mo[j-1];start0=mo[max(0,j-1-36)]
            assert 18<=start-stop and stop>start0
            stats=metric(V[:,start0:stop+1],days[start0:stop+1])
            val=np.clip(stats['Calmar'],-5.,5.)+.5*np.clip(stats['Sortino'],-5.,5.)
        cand={k:ix[val[ix].argmax()] for k,ix in arms.items()}
        for k,r in trans.items():cand[k]=r[cand[k[:-1]+'0']]
        picks.append([cand[k] for k in adaptive]);sc.append(val);ends.append(stop)
    return np.array(picks).T,np.array(sc),np.array(ends)
def azione(prev,k,r,t):
    n=prev.shape[1];out=np.zeros((n,2),np.int8)
    if k<0:return out
    u=prev[k].copy()
    u[:,:,list([[2],[1,2],[0,2],[0]][t])]=-np.inf
    scores=np.where(np.isfinite(u),u,-np.inf).reshape(n,-1)
    j=scores.argmax(1);go=scores.max(1)>r
    out[go,j[go]//3]=j[go]%3+1
    return out
def applica(pl,actions,ix,alt,end):
    r=ix.searchsorted(np.arange(end),'right')-1
    assert (ix[r]<=np.arange(end)).all()
    active=(np.arange(end)-ix[r])[:,None]<5
    pl=copia(pl);ids,wt,mode,br,cp,shock,mm,shift=pl
    act=actions[r]*active
    wt[:end]*=np.where(act==1,0.,np.where(act==3,.5,1.))
    rows,cols=np.where(act==2)
    if len(rows):
        ids[rows,cols]=alt[r[rows]]
        assert (alt[r[rows]]>=0).all() and (ids[rows,0]!=ids[rows,1]).all()
        mm[rows,cols]=1.;shift[rows,cols]=0
    assert (wt[:end]>=0).all() and (wt[:end].sum(1)<=1.00000000001).all()
    return pl
def generate(b,stop,ix,prev,alt,end):
    book=[];acts=[]
    for j,k,r,t in config:
        act=azione(prev[j],k,r,t)
        pl=applica(piano(b,stop,contesti[j]),act,ix,alt,end)
        book.append(pl);acts.append(act)
    return book,np.array(acts)
def stitch(book,mo,choice,end):
    daily=choice[mo.searchsorted(np.arange(end),'right')-1]
    pl=[x.copy() for x in book[0]]
    for i in np.unique(daily):
        d=np.flatnonzero(daily==i)
        for idx in (0,1,6,7):pl[idx][d]=book[i][idx][d]
    return tuple(pl),cfg[daily,2]
def simulate(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'prev_{g}_{m}.npz') as ar:
        ix=ar['ix'];prev=ar['prev'];np.testing.assert_equal(ix,a['ix'])
    with np.load(e.Q/f'effetti_{g}_{m}.npz') as ar:basevals=ar['base']
    book,acts=generate(b,stop,ix,prev,a['alt'],end)
    cut=mo[48];n=sum(ix<cut)
    short=[tuple(x[:cut] for x in pl) for pl in b]
    tiny,aa=generate(short,stop[:cut],ix[:n],prev[:,:,:n],a['alt'][:n],cut)
    np.testing.assert_equal(aa,acts[:,:n])
    for x,y in zip(book,tiny):
        for j in (0,1,6,7):np.testing.assert_equal(x[j][:cut],y[j])
    assert ((acts>0).sum(2)<=1).all()
    cache={};rows=[];allv=[];orders=[];bounds=[0];err=0;prefix=0
    def account(pl,exc):
        nonlocal err
        sig=hashlib.sha256()
        for x in (pl[0],pl[1],pl[6],pl[7],exc):sig.update(x[:end].tobytes())
        uid=sig.digest()
        if uid not in cache:
            cache[uid]=evalua(m,pl,end,exc,z['keep'])
            err=max(err,cache[uid][-1])
        return cache[uid]
    def keep(name,pl,exc,check=False):
        nonlocal prefix
        v,f,lim,er=account(pl,exc)
        if check:
            u=tuple(np.pad(x[:cut],[(0,len(x)-cut)]+[(0,0)]*(x.ndim-1)) for x in pl)
            vx,fx,*_=evalua(m,u,cut,exc[:cut],z['keep'])
            assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
            prefix+=1
        row=w.record(m,g,name,'cap_rit',f,v,lim,w.exposure(m,v,f),days)
        rows.append(row);allv.append(v)
        if g=='FULL' or name in ('VITA','TEMPI','RELATIVA','BP','RINVIO','RISTIMA_RINVIO','LIBERA'):
            orders.append(f);bounds.append(bounds[-1]+len(f))
        else:bounds.append(bounds[-1])
    vv=[]
    for i,pl in enumerate(book):
        v=account(pl,np.full(end,cfg[i,2]))[0]
        if cfg[i,3]==-1:np.testing.assert_equal(v,basevals[config[i][0]])
        vv.append(v)
    inside=len(cache);V=np.array(vv)
    picks,sc,last=scegli(V,mo,days)
    pp,ss,ll=scegli(V[:,:cut+1],mo[:49],days[:cut+1])
    for x,y in [(picks[:,:48],pp),(sc[:48],ss),(last[:48],ll)]:np.testing.assert_equal(x,y)
    for tag,i in fixed.items():keep(tag,book[i],np.full(end,cfg[i,2]),True)
    keep('RINVIO',book[fixed['VITA']],np.ones(end,dtype=int),True)
    for i,k in enumerate(adaptive):
        pl,exc=stitch(book,mo,picks[i],end)
        sub,ee=stitch(tiny,mo[:49],pp[i],cut)
        for x,y in zip(pl,sub):np.testing.assert_equal(x[:cut],y[:cut])
        np.testing.assert_equal(exc[:cut],ee)
        keep(k,pl,exc,True)
    with np.load(e.Q/f'run_{g}_{m}.npz') as ar:
        k=list(ar['nomi']).index('DIRETTA')
        allv.append(ar['v'][k])
    wr=pd.read_csv(e.Q/f'esiti_{g}_{m}.csv')
    rows.append(wr[(wr.metodo=='DIRETTA')&(wr.scenario=='cap_rit')].iloc[0].to_dict());bounds.append(bounds[-1])
    labels=[r['metodo'] for r in rows]
    data=dict(v=np.stack(allv),nomi=labels,ix=ix,mo=mo,dates=days,ordini=np.concatenate(orders),lim=bounds,
        segnali=np.stack([acts[i] for i in fixed.values()]),scelte=picks,score=sc,last=last)
    for j,s in enumerate(w.scenes):
        if j==3:continue
        vs=[]
        for tag in ['BP','RELATIVA','VITA']:
            pl=book[fixed[tag]]
            v,f,lim,er=w.run(m,tag,pl,end,s)
            assert z['keep'][f['id']].all()
            err=max(err,er)
            rows.append(w.record(m,g,tag,s,f,v,lim,w.exposure(m,v,f),days));vs.append(v)
        data['v'+str(j)]=np.stack(vs)
    for r in rows:
        if r['metodo'] in ('BP','TEMPI','RELATIVA','REL_RINVIO'):
            v0=wr[(wr.metodo==r['metodo'])&(wr.scenario==r['scenario'])].iloc[0]
            assert r['impronta']==v0.impronta
    np.savez_compressed(Q/f'run_{g}_{m}.npz',**data)
    pd.DataFrame(rows).to_csv(Q/f'esiti_{g}_{m}.csv',index=False)
    report=[m,g,len(config),inside,len(cache),len(labels),prefix,len(rows),err,sum(r['ordini'] for r in rows)]
    print(*report,flush=True)
    return report
if __name__=='__main__':
    data=batch(simulate)
    if not sys.argv[1:]:
        salva('controlli',data,'area gruppo candidati interni_distinti distinti rami prefissi conti erroreNAV ordini'.split())
        salva('configurazioni',cfg,'base stop rinvio stimatore soglia azione'.split())
        u=pd.concat([pd.read_csv(Q/f'esiti_{g}_{m}.csv') for g in gruppi for m in aree])
        u.to_csv(Q/'universi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        salva('cataloghi',u[(u.gruppo=='FULL')&~u.metodo.isin(adaptive[1:])].drop(columns=['impronta']))
