"""Interventi isolati, percorsi esterni e scelte interne."""
from previsione import *
# contesto, stimatore -1 nessun intervento, riserva 0/1/2, taglio 0/1/2/3.
# L'ordinamento serve solo per le parità e i primi 25 mesi.
config=[(j,k,r,s) for j in range(12) for k in [-1,0,1,2] for r in [1,0,2] for s in [1,0,2,3] if k!=-1 or r==s==1]
cfg=np.array([(*contesti[j],k,r,s) for j,k,r,s in config])
def indices(**kw):
    d=np.ones(len(config),bool)
    for k,v in kw.items():d&=np.isin(cfg[:,'bsekrt'.index(k)],v)
    return np.flatnonzero(d)
def locate(b=2,s=0,e=0,k=2,r=2,t=1):
    if k==-1:r=t=1
    return config.index((contesti.index((b,s,e)),k,r,t))
fixed={'BP':locate(b=0,k=-1),'TEMPI':locate(b=1,k=-1),'RELATIVA':locate(k=-1),'REL_RINVIO':locate(k=-1,e=1),
       'TEORIA':locate(k=0),'TEORIA_5':locate(k=0,r=1),'FISSA100':locate(k=1),'FISSA100_5':locate(k=1,r=1),
       'DIRETTA':locate(),'ZERO_PB':locate(r=0),'CINQUE_PB':locate(r=1),'QUARTO':locate(t=0),'TUTTO':locate(t=2),'MISURA':locate(t=3),
       'RISTIMA_RINVIO':locate(e=1),'DIRETTA_BP':locate(b=0),'DIRETTA_TEMPI':locate(b=1),'STRETTO':locate(s=1)}
# Trasferire solo la modifica in esame. Le stime sono sempre ricalcolate se cambia il contesto.
ques={'previsione':({'k':0},{'k':2}),'selezione':({'k':1},{'k':2}),
      'attivazione':({'k':-1},{'k':2}),'margine':({'k':2,'r':0},{'r':1}),'dinamica':({'k':2,'r':1},{'r':2}),
      'quarto':({'k':2,'t':1},{'t':0}),'tutto':({'k':2,'t':1},{'t':2}),'misura':({'k':2,'t':1},{'t':3}),
      'rinvio':({'e':0},{'e':1}),'rinvio_attivo':({'k':2,'e':0},{'e':1}),'stop':({'s':0},{'s':1}),
      'tempi':({'b':0},{'b':1}),'relativa':({'b':1},{'b':2})}
def make_masks():
    spec={'LIBERA':np.arange(len(config))}
    transfers={}
    for k,(cond,change) in ques.items():
        spec[k+'_0']=indices(**cond);spec[k+'_1']=indices(**{**cond,**change})
        im=np.full(len(config),-1)
        for ii in spec[k+'_0']:
            prm=dict(zip('bsekrt',cfg[ii]))
            if k=='attivazione':prm.update(r=2,t=1)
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
def azione(prev,bar,k,r,t):
    if k==-1:return np.zeros(prev.shape[:2])
    s=prev[:,:,k];hurdle=(0.,5.,bar[:,k,None])[r]
    fire=s[:,:,1]>hurdle
    return np.where(fire,sizes[s.argmax(2)] if t==3 else sizes[t],0.)
def generate(b,stop,ix,prev,bar,end):
    r=ix.searchsorted(np.arange(end),'right')-1
    assert (ix[r]<=np.arange(end)).all()
    active=(np.arange(end)-ix[r])[:,None]<5
    book=[];acts=[]
    for j,k,t,s in config:
        pl=piano(b,stop,contesti[j])
        cut=azione(prev[j],bar[j],k,t,s)
        wt=pl[1]
        wt[:end]*=1.-cut[r]*active
        assert (wt[:end]>=0).all() and (wt[:end].sum(1)<=1.00000000001).all()
        book.append(pl);acts.append(cut)
    return book,np.array(acts)
def stitch(book,mo,choice,end):
    daily=choice[mo.searchsorted(np.arange(end),'right')-1]
    pl=[x.copy() for x in book[0]]
    for i in np.unique(daily):
        d=np.flatnonzero(daily==i)
        for idx in (1,6,7):pl[idx][d]=book[i][idx][d]
    return tuple(pl),cfg[daily,2]
def simulate(job):
    g,m=job;z,a,b,stop=carica(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(Q/f'prev_{g}_{m}.npz') as ar:
        ix=ar['ix'];prev=ar['prev'];bar=ar['bar']
    with np.load(Q/f'effetti_{g}_{m}.npz') as ar:basevals=ar['base']
    book,acts=generate(b,stop,ix,prev,bar,end)
    cut=mo[48];n=sum(ix<cut)
    short=[tuple(np.pad(x[:cut],[(0,len(x)-cut)]+[(0,0)]*(x.ndim-1)) for x in pl) for pl in b]
    tiny,aa=generate(short,stop,ix[:n],prev[:,:n],bar[:,:n],cut)
    np.testing.assert_equal(aa,acts[:,:n])
    for x,y in zip(book,tiny):
        np.testing.assert_equal(x[1][:cut],y[1][:cut])
    for tag in ['QUARTO','TUTTO','MISURA']:
        np.testing.assert_equal(acts[fixed[tag]]>0,acts[fixed['DIRETTA']]>0)
    cache={};rows=[];allv=[];orders=[];bounds=[0];err=0;prefix=0
    def account(pl,e):
        nonlocal err
        sig=hashlib.sha256()
        for x in (pl[1],pl[6],pl[7],e):sig.update(x[:end].tobytes())
        uid=sig.digest()
        if uid not in cache:
            cache[uid]=evalua(m,pl,end,e,z['keep'])
            err=max(err,cache[uid][-1])
        return cache[uid]
    def keep(name,pl,e,check=False):
        nonlocal prefix
        v,f,lim,er=account(pl,e)
        if check:
            u=tuple(np.pad(x[:cut],[(0,len(x)-cut)]+[(0,0)]*(x.ndim-1)) for x in pl)
            vx,fx,*_=evalua(m,u,cut,e[:cut],z['keep'])
            assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
            prefix+=1
        row=w.record(m,g,name,'cap_rit',f,v,lim,w.exposure(m,v,f),days)
        rows.append(row);allv.append(v)
        if g=='FULL' or name in ('DIRETTA','TEMPI','RELATIVA','BP','RINVIO','RISTIMA_RINVIO'):
            orders.append(f);bounds.append(bounds[-1]+len(f))
        else:bounds.append(bounds[-1])
    vv=[]
    for i,pl in enumerate(book):
        e=np.full(end,cfg[i,2])
        v=account(pl,e)[0]
        if cfg[i,3]==-1:np.testing.assert_equal(v,basevals[config[i][0]])
        vv.append(v)
    inside=len(cache);V=np.array(vv)
    picks,sc,last=scegli(V,mo,days)
    pp,ss,ll=scegli(V[:,:cut+1],mo[:49],days[:cut+1])
    for x,y in [(picks[:,:48],pp),(sc[:48],ss),(last[:48],ll)]:np.testing.assert_equal(x,y)
    for tag,i in fixed.items():keep(tag,book[i],np.full(end,cfg[i,2]),True)
    keep('RINVIO',book[fixed['DIRETTA']],np.ones(end,dtype=int),True)
    for i,k in enumerate(adaptive):
        pl,e=stitch(book,mo,picks[i],end)
        sub,ee=stitch(tiny,mo[:49],pp[i],cut)
        for x,y in zip(pl,sub):np.testing.assert_equal(x[:cut],y[:cut])
        np.testing.assert_equal(e[:cut],ee)
        keep(k,pl,e,True)
    # I confronti W36 devono riprodurre sia ordini sia saldi.
    with np.load(w.Q/f'run_{g}_{m}.npz') as ar:
        for i in range(3):
            loc=ar['r3'][i];bb=ar['b3']
            np.testing.assert_equal(ar['v3'][loc],allv[i]);np.testing.assert_equal(ar['f3'][bb[loc]:bb[loc+1]],orders[i])
    labels=[r['metodo'] for r in rows]
    data=dict(v=np.stack(allv),nomi=labels,ix=ix,mo=mo,dates=days,ordini=np.concatenate(orders),lim=bounds,
        segnali=np.stack([acts[i] for i in fixed.values()]),scelte=picks,score=sc,last=last)
    for j,s in enumerate(w.scenes):
        if j==3:continue
        vs=[]
        for tag in ['BP','RELATIVA','DIRETTA','TEORIA']:
            pl=book[fixed[tag]]
            v,f,lim,er=w.run(m,tag,pl,end,s)
            assert z['keep'][f['id']].all()
            err=max(err,er)
            rows.append(w.record(m,g,tag,s,f,v,lim,w.exposure(m,v,f),days));vs.append(v)
        data['v'+str(j)]=np.stack(vs)
    np.savez_compressed(Q/f'run_{g}_{m}.npz',**data)
    pd.DataFrame(rows).to_csv(Q/f'esiti_{g}_{m}.csv',index=False)
    report=[m,g,len(config),inside,len(cache),len(labels),prefix,len(rows),err,sum(r['ordini'] for r in rows)]
    print(*report,flush=True)
    return report
if __name__=='__main__':
    data=batch(simulate)
    if not sys.argv[1:]:
        salva('controlli',data,'area gruppo candidati interni_distinti distinti rami prefissi conti erroreNAV ordini'.split())
        salva('configurazioni',cfg,'base stop rinvio stimatore soglia taglio'.split())
        u=pd.concat([pd.read_csv(Q/f'esiti_{g}_{m}.csv') for g in gruppi for m in aree])
        u.to_csv(Q/'universi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        salva('cataloghi',u[u.gruppo=='FULL'].drop(columns=['impronta']))
