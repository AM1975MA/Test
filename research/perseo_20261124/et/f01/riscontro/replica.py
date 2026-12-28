"""Riscontro del conto e della composizione. Le prove PARI, P1 e P2 tengono fissa la somma giornaliera dei pesi del contesto."""
from prepara import *
from motore import Distanza,simula
from nucleo import *
from metodi import pieces,combine,ratios
import time
extra=root/'extra';extra.mkdir(exist_ok=True)
modes=['COPPIA','SOLO1','SOLO2','TUTTO1','TUTTO2','PARI','P1','P2']
def create(m,g):
    job=(m,g)
    with arc(31) as a,arc(35) as b,arc(39) as c,arc(40) as d:
        z=get(a,job,'seg')
        with np.load(io.BytesIO(a.read(f'W31/privato/distanze/{g}_I.npz'))) as f:cache[m]['dist']=f[m]
        st=get(a,job,'test',['st'])['st']
        w=get(b,job,fields=['pesi','ids'])
        src=get(c,job,'dati')
        u=get(d,job);pr=get(d,job,'pred')
    ix=src['ix'];ps=[];mo=z['mo'];end=mo[-1]
    assert np.array_equal(u['keep'],z['keep']) and np.array_equal(u['dates'],z['dates'])
    assert np.array_equal(z['BP_ids'][ix],src['ids'])
    for j,(base,s,r) in enumerate(ctx):
        shift=np.select([st==2,(st==1)|(st==3)],[1,-1],0) if base==2 else np.zeros_like(st)
        mm=np.where(st==1,.85,1.) if s else np.ones_like(st,float)
        np.testing.assert_equal(w['ids'][base],z['BP_ids'][:-1])
        pl=tuple(z['BP_'+k] for k in ('ids','w','mode','br','cap','shock'))+(np.vstack([mm,[1.,1.]]),np.vstack([shift,[0,0]])+r)
        pl=list(pl);pl[1]=np.vstack([w['pesi'][base],[0.,0.]])
        np.testing.assert_equal(pl[1][ix],src['pesi'][j]);ps.append(pl)
    return z,ps,src,u,pr
def change(w,j):
    valid=(w>0).all(1);total=w.sum(1)
    if j in [1,2,3,4,6,7]:
        k=0 if j in [1,3,6] else 1
        if j>2:w[valid,k]=total[valid]
        if j>5:w[valid,1-k]=0.
        else:w[:,1-k]=0.
    if j==5:w[valid]=total[valid,None]/2
    if j in [0,5,6,7]:np.testing.assert_equal(w.sum(1),total)
def gridscore(V,mo,d):
    mat=np.zeros((82,len(V)))
    for i in range(25,82):
        sl=slice(mo[max(0,i-37)],mo[i-1]+1)
        assert mo[i]-mo[i-1]>=18
        mat[i]=score(V[:,sl],d[sl])
    return mat
def runjob(job):
    m,g=job;start=time.time()
    z,ps,x,u,p=create(m,g);days=pd.DatetimeIndex(z['dates']);mo=z['mo'];ix=x['ix'];end=mo[-1];book=options(p['v'])
    months=np.searchsorted(mo,ix,'right')-1
    assert ix[0]==0 and max(np.diff(ix))<=5
    stamps=np.searchsorted(ix,np.arange(end),'right')-1
    memo={};tot=0;rows=[]
    def plan(j,i):
        if np.ndim(i)==0:sel=np.full(len(ix),i)
        else:sel=i[months]
        sc=cid[sel[stamps]];pl=list(ps[sc[0]])
        for r in (0,1,6,7):pl[r]=pl[r].copy()
        for ctx0 in np.unique(sc):
            a=sc==ctx0
            for r in (1,6,7):pl[r][:-1][a]=ps[ctx0][r][:-1][a]
        change(pl[1],j)
        return pl,book[sel,np.arange(len(ix))],x['alt'][np.arange(len(ix)),cfg[sel,3]],cfg[sel,2]
    def run(j,i,scen=3,cut=False,frozen=None):
        nonlocal tot
        if frozen is not None:pl=frozen;op=None
        else:pl,op,alt,att=plan(j,i)
        stop=mo[48] if cut else end
        if cut:
            for a in (0,1,6,7):pl[a][stop:]=0
        if scen==3 and not cut:
            h=hashlib.sha256()
            for a in (pl[1],pl[6],pl[7],op,alt,att):h.update(a.tobytes())
            sig0=h.digest()
            if sig0 in memo:return memo[sig0]
        dist=Distanza(m,pl,None)
        dist.mark=None
        if op is not None and np.any(op):
            dist.mark=np.full(end,-1,int);dist.mark[ix]=np.arange(len(ix))
            dist.until=np.minimum(ix+5,np.r_[ix[1:],end])
            dist.bits=np.zeros(len(ix),np.uint8);dist.acts=dist.bits.copy()
            dist.options=op;dist.other=alt;dist.extra=att
        lag=int(scen in [1,3,4]);bps,slip=(30,50) if scen==4 else (15,10);vol=[1.,1.,.1,.1,.01][scen]
        v,o,lim=simula(m,pl[0],pl[1],pl[2],dist,pl[4],0,stop,lag,bps,slip,1,vol,pl[5]);tot+=1
        assert np.isfinite(v).all() and (v>0).all() and z['keep'][o['id']].all() and (o['day']<stop).all()
        if scen==3 and not cut:memo[sig0]=(v,o,lim,pl)
        return v,o,lim,pl
    def add(k,res,scen=3):
        v,o,lim,pl=res
        rows.append([m,g,k,scen,*metric(v,days),len(o),o['fee'].sum(),*lim,hashlib.sha256(v.tobytes()+o.tobytes()).hexdigest()])
    if os.getenv('RIESAME'):
        with np.load(extra/f'{g}_{m}.npz') as ar:
            V=np.vstack([ar['v'],ar['slots']]);sel=ar['sel']
        blocks=np.stack([pieces(V[:,a:b+1]) for a,b in zip(mo,mo[1:])])
        nd=np.diff(days[mo].values)/np.timedelta64(1,'D')
        Z=np.zeros((4,82,len(V)))
        for j in range(25,82):
            a,b=max(0,j-37),j-1
            for k,begin in enumerate([None,a,(a+b-6)//2,b-6]):
                sub=np.arange(a,b)
                if k:sub=sub[(sub<begin)|(sub>=begin+6)]
                assert sub[-1]<j-1 and mo[j]-mo[sub[-1]+1]>=18
                st=blocks[sub[0]]
                for t in sub[1:]:st=combine(st,blocks[t])
                s=ratios(st,nd[sub].sum()/365.2425).clip(-5,5)
                Z[k,j]=s[:,0]+.5*s[:,1]
        compare(Z[0,:,:393],u['score'])
        for k,name in enumerate(['inizio','centro','fine'],1):
            for method in ('attiva_0','attiva_1','LIBERA','soloE_1','rientro_0','rientro_1'):
                allowed=arms[method]
                pick=allowed[Z[k,:,:393][:,allowed].argmax(1)]
                prior=u['scelte'][adaptive.index(method)]
                res=run(0,pick);add(method,res,name);rows[-1].append(int((pick!=prior).sum()))
            for j,method in enumerate(modes):
                pick=Z[k,:,393+8*j:401+8*j].argmax(1)
                res=run(j,pick);add(method,res,name);rows[-1].append(int((pick!=sel[j]).sum()))
        print(m,g,len(rows),flush=True)
        return rows
    V=np.stack([run(0,i)[0] for i in range(393)])
    np.testing.assert_equal(V[:8],x['nav'])
    mat=gridscore(V,mo,days);compare(mat,u['score'])
    def choose(val):
        picks={k:sub[val[:,sub].argmax(1)] for k,sub in arms.items()}
        for k,r in trans.items():picks[k]=r[picks[k[:-1]+'0']]
        return picks
    picks=choose(mat)
    np.testing.assert_equal(np.stack([picks[k] for k in adaptive]),u['scelte'])
    for j,k in enumerate(u['nomi']):
        res=run(0,fixed[k] if k in fixed else picks[k])
        a,b=u['lim'][j:j+2]
        np.testing.assert_equal(res[0],u['v'][j]);np.testing.assert_equal(res[1],u['ordini'][a:b]);add(k,res)
    memo.clear()
    si=[];ad=[];select=[];compare_slot=[]
    for j,k in enumerate(modes):
        slot=np.stack([run(j,c)[0] for c in range(8)])
        si.append(slot);sm=gridscore(slot,mo,days)
        pick=sm.argmax(1);select.append(pick)
        if j==0:compare(sm,mat[:,:8])
        for mode,choice in [('F',0),('T',select[0]),('R',pick)]:
            label=k+'_'+mode;res=run(j,choice);add(label,res);ad.append(res[0])
            short=run(j,choice,cut=True)
            np.testing.assert_equal(short[0],res[0][:mo[48]+1]);np.testing.assert_equal(short[1],res[1][res[1]['day']<mo[48]])
            if mode!='T':
                for scen in [0,1,2,4]:add(label,run(j,choice,scen,frozen=res[-1]),scen)
    mask=ps[0][1][:-1]>0;mask_r=ps[4][1][:-1]>0
    trace=[m,g,tot,len(V),len(u['scelte'])*82,len(u['ordini']),len(ad),int((mask.sum(1)==1).sum()),int((mask_r.sum(1)==1).sum()),int((mask.sum(1)==2).sum()),int((mask_r.sum(1)==2).sum())]
    print(m,g,tot,round(time.time()-start,1),flush=True)
    np.savez_compressed(extra/f'{g}_{m}.npz',v=V,slots=np.vstack(si),adapt=ad,sel=select)
    pd.DataFrame(rows,columns='area gruppo metodo scenario CAGR maxDD Calmar Sortino ordini costi parziali mancate rinvii bloccati coda pendenti massimo impronta'.split()).to_csv(extra/f'{g}_{m}.csv',index=False,float_format='%.13g')
    return trace
if __name__=='__main__':
    jobs=[]
    for m in (sys.argv[1:] or areas):
        initialize(m)
        if os.getenv('PROBE'):print(runjob((m,'FULL')))
        else:
            with get_context('fork').Pool(int(os.getenv('JOBS',3))) as pool:jobs+=pool.map(runjob,[(m,g) for g in groups],chunksize=1)
        cache.clear();market_volume.clear();gc.collect()
    if os.getenv('RIESAME'):
        save(sum(jobs,[]),'perturbazione' + ('_'+'_'.join(sys.argv[1:]) if sys.argv[1:] else ''),'area gruppo metodo omissione CAGR maxDD Calmar Sortino ordini costi parziali mancate rinvii bloccati coda pendenti massimo impronta cambi')
    elif not sys.argv[1:] and not os.getenv('PROBE'):save(jobs,'riesecuzione','area gruppo simulazioni interni scelte ordini prefissi singolo_BP singolo_REL due_BP due_REL')
