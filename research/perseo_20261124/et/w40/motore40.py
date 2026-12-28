"""Una modifica per revisione, solo per ETF assenti nella posizione nota del conto."""
from stima40 import *
import motore39 as core
from motore39 import (w,e,old,ctx,copia,batch,metric,simulate,hashlib,aree,gruppi,carica,piani,itertools)
# b esposizione, s stop, r rientro, a ranking, q calibrazione, h soglia, k politica.
# k -1 invariata, 0 sola alternativa, 1 rigorosa, 2 prudente, 3 solo liquidità rigorosa, 4 NUOVI W39.
config=[(*c,0,0,5,-1) for c in ctx]+[(*c,a,q,h,k) for c in ctx for a in range(2) for q in range(2) for h in (5,20,0) for k in range(4)]
config.append((2,0,0,0,0,5,4))
cfg=np.array(config);cid=np.array([ctx.index(x[:3]) for x in config]);keys='bsraqhk'
def locate(b=2,s=0,r=0,a=0,q=1,h=0,k=1):
    return config.index((b,s,r,a,q,h,k)) if k!=-1 else ctx.index((b,s,r))
def indices(**kw):
    d=np.ones(len(config),bool)
    for k,v in kw.items():d&=np.isin(cfg[:,keys.index(k)],v)
    return np.flatnonzero(d)
fixed={'BP':locate(b=0,k=-1),'RELATIVA':locate(k=-1),'SOLO_E':locate(q=0,h=5,k=0),'NUOVI':locate(q=0,h=5,k=4),
       'QUALITA':locate(),'GREZZA':locate(q=0),'FISSA5':locate(h=5),'FISSA20':locate(h=20),'SENZA_L':locate(k=0),
       'PRUDENTE':locate(k=2),'SOLO_L':locate(k=3),'RANGO':locate(a=1),'BASE_BP':locate(b=0),'STRETTO':locate(s=1),'RIENTRO':locate(r=1),
       'CORRETTA_E5':locate(h=5,k=0),'GREZZA_E20':locate(q=0,h=20,k=0),'GREZZA_ERM':locate(q=0,k=0)}
ques={'attiva':({'k':-1},{'k':1}),'calibra':({'k':1,'q':0},{'q':1}),'soglia20':({'k':1,'h':5},{'h':20}),
      'errore':({'k':1,'h':5},{'h':0}),'errore20':({'k':1,'h':20},{'h':0}),
      'attesa':({'k':0},{'k':1}),'prudenza':({'k':1},{'k':2}),'ingresso':({'k':3},{'k':1}),
      'rango':({'k':1,'a':0},{'a':1}),'esposizione':({'k':1,'b':0},{'b':2}),'stop':({'k':1,'s':0},{'s':1}),'rientro':({'k':1,'r':0},{'r':1}),
      'soloE':({'k':-1},{'k':0}),'soloL':({'k':-1},{'k':3})}
confronti={'attiva':('QUALITA','RELATIVA'),'calibra':('QUALITA','GREZZA'),'soglia20':('FISSA20','FISSA5'),
 'errore':('QUALITA','FISSA5'),'errore20':('QUALITA','FISSA20'),'attesa':('QUALITA','SENZA_L'),'prudenza':('PRUDENTE','QUALITA'),
 'ingresso':('QUALITA','SOLO_L'),'rango':('RANGO','QUALITA'),'esposizione':('QUALITA','BASE_BP'),
 'stop':('STRETTO','QUALITA'),'rientro':('RIENTRO','QUALITA'),'soloE':('SENZA_L','RELATIVA'),'soloL':('SOLO_L','RELATIVA')}
def make_masks():
    spec={'LIBERA':np.arange(len(config)-1)}
    transfers={}
    for k,(cond,change) in ques.items():
        spec[k+'_0']=indices(**cond);spec[k+'_1']=indices(**{**cond,**change})
        im=np.full(len(config),-1)
        for ii in spec[k+'_0']:
            prm=dict(zip(keys,cfg[ii]))
            if prm['k']==-1:prm.update(q=1,h=0)
            im[ii]=locate(**{**prm,**change})
            assert im[ii] in spec[k+'_1']
        transfers[k+'_T']=im
    return spec,transfers
arms,trans=make_masks();adaptive=list(arms)+list(trans)
def scelta(v,a,q,h,k):
    n=v.shape[1];op=np.zeros((n,4),np.uint8)
    if k==-1:return op
    L=v[q,:,:,0];E=v[q,:,:,1+a]
    H=np.maximum(5.,v[2,:,:,1+a]*.10) if not h else h
    if k==4:
        att=L>=E;value=np.maximum(L,E)-H
    else:
        wait=np.minimum(L,L-E)+(H if k==2 else -H)
        att=(wait>=0 if k==2 else wait>0) if k!=0 else np.zeros_like(L,bool)
        value=np.where(att,np.maximum(wait,1.e-12),-np.inf if k==3 else E-H)
    good=np.isfinite(E)&np.isfinite(L)&(value>0)
    value=np.where(good,value,-np.inf)
    code=np.where(good,np.where(att,4,2)+np.array([0,4]),0)
    op[:,0]=np.where(value[:,0]>=value[:,1],code[:,0],code[:,1])
    op[:,1]=code[:,1];op[:,2]=code[:,0]
    return op
def options(fore):return np.stack([scelta(fore[cid[i]],*c[3:]) for i,c in enumerate(config)])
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
def rules(ps,ix,end,alt,book,choice,mo):
    if np.ndim(choice)==0:
        i=int(choice);return ps[cid[i]],book[i],alt[:,cfg[i,3]],np.full(len(ix),cfg[i,2])
    ixmo=mo.searchsorted(ix,'right')-1
    sel=choice[ixmo];op=book[sel,np.arange(len(ix))]
    periods=ix.searchsorted(np.arange(end),'right')-1
    d=cid[sel[periods]]
    pl=copia(ps[d[0]])
    for i in np.unique(d):
        ticks=np.flatnonzero(d==i)
        for idx in (1,6,7):pl[idx][ticks]=ps[i][idx][ticks]
    return pl,op,alt[np.arange(len(ix)),cfg[sel,3]],cfg[sel,2]
def prep(g,m):
    z,a,b,stop=carica(g,m);ps=piani(b,stop)
    with np.load(S/f'dati_{g}_{m}.npz') as ar:
        ix=ar['ix'];alt=ar['alt'];base=ar['nav'];np.testing.assert_equal(ix,a['ix'])
        np.testing.assert_equal(ps[0][0][ix],ar['ids'])
        np.testing.assert_equal(np.array([pl[1][ix] for pl in ps]),ar['pesi'])
    with np.load(Q/f'pred_{g}_{m}.npz') as ar:
        fore=ar['v'];np.testing.assert_equal(ix,ar['ix']);np.testing.assert_equal(z['mo'],ar['mo'])
    return z,ps,ix,alt,base,fore
stress=['BP','RELATIVA','SOLO_E','NUOVI','QUALITA','PRUDENTE','LIBERA','attiva_1']
def work(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    book=options(fore)
    cut=mo[48];n=sum(ix<cut);small=options(fore[:,:,:n])
    np.testing.assert_equal(small,book[:,:n])
    cache={};rows=[];allv=[];orders=[];bounds=[0];signals=[];states=[];err=0;prefix=0
    def account(args):
        nonlocal err
        pl,opt,other,ext=args
        sig=hashlib.sha256()
        for x in (pl[1],pl[6],pl[7],opt,other,ext):sig.update(x.tobytes())
        uid=sig.digest()
        if uid not in cache:
            cache[uid]=simulate(m,args,ix,end,z['keep'])
            err=max(err,cache[uid][3])
        return cache[uid]
    plans={}
    def keep(name,choice):
        nonlocal prefix
        args=rules(ps,ix,end,alt,book,choice,mo)
        v,f,lim,er,act,held,pl=account(args)
        short=rules(ps,ix[:n],cut,alt[:n],small,choice if np.ndim(choice)==0 else choice[:48],mo[:49])
        smallpl=tuple(np.pad(x[:cut],[(0,len(x)-cut)]+[(0,0)]*(x.ndim-1)) for x in short[0])
        vx,fx,_,_,ax,hx,_=simulate(m,(smallpl,*short[1:]),ix[:n],cut,z['keep'])
        assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
        assert np.array_equal(ax,act[:n]) and np.array_equal(hx,held[:n])
        assert np.array_equal(act,args[1][np.arange(len(ix)),held])
        assert set(act).issubset({0,2,4,6,8})
        prefix+=1
        if name in stress:
            plans[name]=pl
            vc,fc,*_=w.run(m,name,pl,end,'cap_rit')
            np.testing.assert_array_equal(vc,v);np.testing.assert_array_equal(fc,f)
        row=w.record(m,g,name,'cap_rit',f,v,lim,w.exposure(m,v,f),days)
        row['E']=int(np.isin(act,[2,6]).sum());row['L']=int(np.isin(act,[4,8]).sum())
        rows.append(row);allv.append(v);signals.append(act);states.append(held)
        orders.append(f);bounds.append(bounds[-1]+len(f))
    vv=[]
    for i in range(len(cfg)):
        v=account(rules(ps,ix,end,alt,book,i,mo))[0]
        if cfg[i,6]==-1:np.testing.assert_equal(v,base[cid[i]])
        vv.append(v)
    inside=len(cache);V=np.array(vv)
    picks,sc,last=scegli(V,mo,days)
    pp,ss,ll=scegli(V[:,:cut+1],mo[:49],days[:cut+1])
    for x,y in [(picks[:,:48],pp),(sc[:48],ss),(last[:48],ll)]:np.testing.assert_equal(x,y)
    for tag,i in fixed.items():keep(tag,i)
    for i,k in enumerate(adaptive):keep(k,picks[i])
    labels=[r['metodo'] for r in rows]
    data=dict(v=np.stack(allv),nomi=labels,ix=ix,mo=mo,dates=days,ordini=np.concatenate(orders),lim=bounds,
        azioni=signals,stati=states,scelte=picks,score=sc,last=last,keep=z['keep'])
    for j,s in enumerate(w.scenes):
        if j==3:continue
        vs=[]
        for tag in stress:
            v,f,lim,er=w.run(m,tag,plans[tag],end,s)
            assert z['keep'][f['id']].all()
            err=max(err,er)
            rows.append(w.record(m,g,tag,s,f,v,lim,w.exposure(m,v,f),days));vs.append(v)
        data['v'+str(j)]=np.stack(vs)
    matched=0
    for r in rows:
        if r['metodo'] in ('BP','RELATIVA','SOLO_E','NUOVI'):
            assert r['impronta']==prior.loc[(m,g,r['metodo'],r['scenario'])]
            matched+=1
    assert matched==20
    np.savez_compressed(Q/f'run_{g}_{m}.npz',**data)
    pd.DataFrame(rows).to_csv(Q/f'esiti_{g}_{m}.csv',index=False)
    report=[m,g,len(config),inside,len(cache),len(labels),prefix,len(rows),err,sum(r['ordini'] for r in rows),matched,int(z['keep'].sum())]
    print(*report,flush=True)
    return report
if __name__=='__main__':
    prior=pd.concat([pd.read_csv(S/f'universi{k}.csv.gz') for k in ('','B')]).set_index(['area','gruppo','metodo','scenario']).impronta
    assert prior.index.is_unique
    data=batch(work)
    if not sys.argv[1:]:
        salva('controlli',data,'area gruppo candidati interni_distinti distinti rami prefissi conti erroreNAV ordini riscontri titoli'.split())
        salva('configurazioni',cfg,'base stop rientro rango calibra soglia azioni'.split())
        u=pd.concat([pd.read_csv(Q/f'esiti_{g}_{m}.csv') for g in gruppi for m in aree])
        priv('universi',u)
        salva('cataloghi',u[(u.gruppo=='FULL')&~u.metodo.isin(adaptive[1:])].drop(columns=['impronta']))
