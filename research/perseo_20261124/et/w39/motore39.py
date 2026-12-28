"""Lettura della posizione prima di aprire la seduta del segnale. Una sola azione per revisione."""
from stato39 import *
import inspect
def build39():
    src=inspect.getsource(w.engine).replace('def engine(policy):','def source(policy):').replace('return old.mot.mot.build(src)','return src')
    env=dict(w.__dict__);exec(src,env)
    src=env['source'](2).replace('if wanted>0:', 'if wanted>0 and (dist.rinvio[h] or j in deferred):')
    target='    for k in range(start,end+1):'
    changed="""    for k in range(start,end+1):
        # Non è ancora stata letta alcuna osservazione della seduta k.
        if k<end and dist.mark[k]>=0:
            ii=dist.mark[k]
            bits=int(ids[k,0] in pos)+2*int(ids[k,1] in pos)
            dist.bits[ii]=bits
            code=int(dist.options[ii,bits])
            if code:
                leg,role=divmod(code-1,4)
                assert ((bits>>leg)&1)==int(role in (0,2))
                dist.acts[ii]=code
                sl=slice(k,dist.until[ii])
                if role in (0,3):w[sl,leg]=0.
                else:
                    alt=dist.other[ii]
                    assert alt>=0 and ids[k,0]!=alt and ids[k,1]!=alt
                    ids[sl,leg]=alt
                    dist.mult[sl,leg]=1.
                    dist.shift[sl,leg]=dist.extra[ii]"""
    assert src.count(target)==1
    return old.mot.mot.build(src.replace(target,changed))
engine39=build39()
# b = base 0/2, s = stop, r = attesa extra, a = ranking alternativo, h = soglia, k = azioni
# -1 invariato, 0 stima unica, 1..15 maschera con V=1 E=2 C=4 L=8.
config=[(*c,a,h,k) for c in ctx for a in range(2) for h in (5,20) for k in (-1,0,15,1,2,4,8,14,13,11,7) if k!=-1 or (a==0 and h==5)]
cfg=np.array(config);cid=np.array([ctx.index(x[:3]) for x in config])
def locate(b=2,s=0,r=0,a=0,h=5,k=15):
    return config.index((b,s,r,a,h,k))
def indices(**kw):
    d=np.ones(len(config),bool)
    for k,v in kw.items():d&=np.isin(cfg[:,'bsrahk'.index(k)],v)
    return np.flatnonzero(d)
fixed={'BP':locate(b=0,k=-1),'RELATIVA':locate(k=-1),'STATO':locate(),'COMUNE':locate(k=0),
       'RANGO':locate(a=1),'ESPOSIZIONE_BP':locate(b=0),'STRETTO':locate(s=1),'RIENTRO':locate(r=1),'SOGLIA20':locate(h=20)}
ques={'attiva':({'k':-1},{'k':15}),'separa':({'k':0},{'k':15}),'rango':({'k':15,'a':0},{'a':1}),
      'esposizione':({'k':15,'b':0},{'b':2}),'stop':({'k':15,'s':0},{'s':1}),'rientro':({'k':15,'r':0},{'r':1}),
      'soglia':({'k':15,'h':5},{'h':20})}
for j,k in enumerate('VECL'):
    fixed['SOLO_'+k]=locate(k=2**j);fixed['NO_'+k]=locate(k=15-2**j)
    ques[k]=({'k':15-2**j},{'k':15});ques['solo'+k]=({'k':-1},{'k':2**j})
def make_masks():
    spec={'LIBERA':np.arange(len(config))}
    transfers={}
    for k,(cond,change) in ques.items():
        spec[k+'_0']=indices(**cond);spec[k+'_1']=indices(**{**cond,**change})
        im=np.full(len(config),-1)
        for ii in spec[k+'_0']:
            prm=dict(zip('bsrahk',cfg[ii]))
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
def options(fore):
    # Quattro scenari di possesso del conto. (configurazione, revisione, stato)
    n=fore.shape[2];out=np.zeros((len(cfg),n,4),np.uint8)
    for j in range(8):
        for a in range(2):
            for pooled in [0,1]:
                scores=np.full((n,4,8),-np.inf)
                for bits in range(4):
                    for c in range(2):
                        st=(bits>>c)&1;v=fore[j,2 if pooled else st,:,c]
                        scores[:,bits,c*4+(0 if st else 3)]=v[:,0]
                        scores[:,bits,c*4+(2 if st else 1)]=v[:,1+a]
                scores=np.where(np.isfinite(scores),scores,-np.inf)
                for k in ([0] if pooled else [15,1,2,4,8,14,13,11,7]):
                    # uscita prevale sul cambio, attesa sull'ingresso in caso di parità
                    order=[0,2,3,1,4,6,7,5];cols=[c for c in order if not k or k&(1<<(c%4))]
                    v=scores[:,:,cols];mx=v.max(2);act=np.asarray(cols)[v.argmax(2)]+1
                    for h in (5,20):out[locate(*ctx[j],a,h,k)]=np.where(mx>h,act,0)
    return out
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
def simulate(m,plan,ix,end,keep):
    basis,opt,alt,ext=plan
    pl=copia(basis);ids,wt,mode,br,cp,shock=pl[:6]
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
    dist.rinvio=np.zeros(end,int);dist.mark=np.full(end,-1,int)
    dist.mark[ix]=np.arange(len(ix));dist.until=np.minimum(ix+5,np.r_[ix[1:],end])
    dist.acts=np.zeros(len(ix),np.uint8);dist.bits=np.zeros(len(ix),np.uint8)
    dist.options=opt;dist.other=alt;dist.extra=ext
    v,f,lim=engine39(m,ids,wt,mode,dist,cp,0,end,1,15,10,1,.10,shock)
    er=e.CAP.check(m,0,end,v,f,dist,1,15,10,.10)
    assert keep[f['id']].all() and (v>0).all() and er<1.e-7
    return v,f,lim,er,dist.acts,dist.bits,pl
def prep(g,m):
    z,a,b,stop=carica(g,m);ps=piani(b,stop)
    with np.load(Q/f'dati_{g}_{m}.npz') as ar:
        ix=ar['ix'];alt=ar['alt'];base=ar['nav'];np.testing.assert_equal(ix,a['ix'])
    with np.load(Q/f'pred_{g}_{m}.npz') as ar:
        fore=ar['fore'];np.testing.assert_equal(ix,ar['ix'])
    return z,ps,ix,alt,base,fore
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
        prefix+=1
        if name in ('BP','RELATIVA','STATO','COMUNE','LIBERA'):
            vc,fc,*_=w.run(m,name,pl,end,'cap_rit')
            np.testing.assert_array_equal(vc,v);np.testing.assert_array_equal(fc,f)
        row=w.record(m,g,name,'cap_rit',f,v,lim,w.exposure(m,v,f),days)
        rows.append(row);allv.append(v);signals.append(act);states.append(held)
        if g=='FULL' or name in ('STATO','COMUNE','RELATIVA','BP','LIBERA','attiva_1','attiva_0'):
            orders.append(f);bounds.append(bounds[-1]+len(f))
        else:bounds.append(bounds[-1])
    vv=[]
    for i in range(len(cfg)):
        v=account(rules(ps,ix,end,alt,book,i,mo))[0]
        if cfg[i,5]==-1:np.testing.assert_equal(v,base[cid[i]])
        vv.append(v)
    inside=len(cache);V=np.array(vv)
    picks,sc,last=scegli(V,mo,days)
    pp,ss,ll=scegli(V[:,:cut+1],mo[:49],days[:cut+1])
    for x,y in [(picks[:,:48],pp),(sc[:48],ss),(last[:48],ll)]:np.testing.assert_equal(x,y)
    for tag,i in fixed.items():keep(tag,i)
    for i,k in enumerate(adaptive):keep(k,picks[i])
    wr=pd.read_csv(o.Q/f'esiti_{g}_{m}.csv')
    with np.load(o.Q/f'run_{g}_{m}.npz') as ar:
        orig=ar['v']
        for k in ['VITA','REL_RINVIO','TEMPI']:
            j=list(ar['nomi']).index(k);allv.append(orig[j])
            rows.append(wr[(wr.metodo==k)&(wr.scenario=='cap_rit')].iloc[0].to_dict());bounds.append(bounds[-1])
    labels=[r['metodo'] for r in rows]
    data=dict(v=np.stack(allv),nomi=labels,ix=ix,mo=mo,dates=days,ordini=np.concatenate(orders),lim=bounds,
        azioni=signals,stati=states,scelte=picks,score=sc,last=last)
    for j,s in enumerate(w.scenes):
        if j==3:continue
        vs=[]
        for tag in ['BP','RELATIVA','STATO','COMUNE']:
            pl=account(rules(ps,ix,end,alt,book,fixed[tag],mo))[-1]
            v,f,lim,er=w.run(m,tag,pl,end,s)
            assert z['keep'][f['id']].all()
            err=max(err,er)
            rows.append(w.record(m,g,tag,s,f,v,lim,w.exposure(m,v,f),days));vs.append(v)
        data['v'+str(j)]=np.stack(vs)
    for r in rows:
        if r['metodo'] in ('BP','RELATIVA'):
            v0=wr[(wr.metodo==r['metodo'])&(wr.scenario==r['scenario'])].iloc[0]
            assert r['impronta']==v0.impronta
    np.savez_compressed(Q/f'run_{g}_{m}.npz',**data)
    pd.DataFrame(rows).to_csv(Q/f'esiti_{g}_{m}.csv',index=False)
    report=[m,g,len(config),inside,len(cache),len(labels),prefix,len(rows),err,sum(r['ordini'] for r in rows)]
    print(*report,flush=True)
    return report
def job(pair):
    try:return work(pair)
    except Exception:traceback.print_exc();raise
if __name__=='__main__':
    data=batch(job)
    if not sys.argv[1:]:
        salva('controlli',data,'area gruppo candidati interni_distinti distinti rami prefissi conti erroreNAV ordini'.split())
        salva('configurazioni',cfg,'base stop rientro rango soglia azioni'.split())
        u=pd.concat([pd.read_csv(Q/f'esiti_{g}_{m}.csv') for g in gruppi for m in aree])
        priv('universi',u)
        salva('cataloghi',u[(u.gruppo=='FULL')&~u.metodo.isin(adaptive[1:])].drop(columns=['impronta']))
