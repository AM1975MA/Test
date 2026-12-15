"""ET56–58. Form S portfolios, then regenerate labels on each actual pair history."""
from u55 import *
sys.path.insert(0,str(P/'et46'))
import europe as e,train as tr
import copy,inspect,functools
from concurrent.futures import ProcessPoolExecutor
from diagnostic import formulas
from common import trim
from types import SimpleNamespace as NS
TWO=['VVSM.DE','USPY.DE'];BLOCK=TWO+ADD[16:21]
SETS={'BASE':[],'S175':ADD[:16],'S191':ADD,'N2':[x for x in ADD if x not in TWO],'N7':[x for x in ADD if x not in BLOCK]}
def init():
    # Extend ET51 without changing the engine or the historical control.
    src=inspect.getsource(e.catalog).replace('==175','==191')
    build=inspect.getsource(e.setup51).replace('==16','==32')
    env=dict(vars(e),ADD=ADD,GLB=ADD[8:],GROUP=SETS)
    exec(src+'\n'+build+'\n'+inspect.getsource(e.choose),env)
    c=env['setup51']()
    assert c.cash==191 and c.cat.index.is_unique
    z=c.cat.loc[ADD].copy()
    ss=[e.snapshot(c,k) for k in c.o.bound[24:-1]]
    for s in ss:
        t=copy.copy(c)
        for field in ('log','vol','close'):setattr(t,field,getattr(t,field)[:s.k])
        u=e.snapshot(t,s.k)
        for g in SETS:assert env['choose'](c,u,'S',g)==env['choose'](c,s,'S',g)
    z['eligible']=np.stack([s.snap.set_index('ticker').loc[ADD].valid.values for s in ss]).sum(0)
    z['first_open']=[c.days[np.where(c.obs[:,c.names.index(t)])[0][0]] for t in ADD]
    z['group']=['PLUS']*16+['EXTRA']*16
    save(z.reset_index(),'extensions')
    return c,ss,env['choose']
@functools.lru_cache(maxsize=1)
def inputs56():return init()
@functools.lru_cache(maxsize=6)
def context(g):
    c,ss,choose=inputs56();ids=c.original_ids.copy()
    rows=[]
    for s,h in zip(ss,c.o.bound[25:]):
        k=s.k;i,j=c.original_ids[k];a,b,w,nel=choose(c,s,'S',g)
        ids[k:h]=[a,b];assert abs(c.o.v[k]-w)<1.e-12
        obs=c.obs[[k,h]][:,[a,b,j]].all()
        pair=c.q['O'][h,[a,b,j]]/c.q['O'][k,[a,b,j]]-1 if obs else [np.nan]*3
        rows.append(dict(group=g,month=str(c.days[k])[:7],date=c.days[k],cutoff=c.days[k-1],end=c.days[h],fav=c.names[a],other=c.names[b],original=c.names[j],weight=w,eligible=nel,changed=b!=j,corr=s.corr[a,b],ret_fav=pair[0],ret_second=pair[1],ret_orig=pair[2]))
    v=copy.copy(c);v.ids=ids;v.c=NS(tape=c.original,start=c.start)
    v.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(v.n)%5==0)
    trail=e.et.trail(v,True)
    v.susp=(trail.visible&trail.state)[c.o.row,ids]
    v.ok=c.o.ok;v.v=c.o.v;v.mi=c.o.mi;v.row=c.o.row;v.u=v.orig;v.bound=c.o.bound;v.cal=c.o.cal
    v.names=np.array(c.names)
    v.details=pd.DataFrame(rows)
    v.original=make(v,1.-v.v.copy())
    if g=='BASE':np.testing.assert_allclose(v.original,c.original,atol=1.e-12)
    return v
def make(c,other):
    # The suspension is determined by the two planned names even at zero allocation, as in ET35.
    t=c.original.copy();sl=slice(c.start,-1)
    w=np.stack([1.-other,other],axis=1)
    w[c.susp]=0.;bad=c.susp.any(axis=1);w[bad]=np.minimum(w[bad],.5)
    w*=c.factor[:,None]
    t[sl]=0.;t[c.row[sl],c.ids[sl]]=w[sl];t[sl,c.cash]=1.-t[sl].sum(1)
    assert np.max(abs(t.sum(1)-1))<1e-10 and t.min()>=-1e-10
    return t
def episode(job):
    g,i=job;c=context(g);k,h=c.bound[i:i+2]
    p=c.close[k-127:k,c.ids[k]]
    feat=formulas(p,c.v[k])['et32'];assert np.isfinite(feat).all()
    # Full history up to decision, then this one-month change, valued at next plan opening.
    r={};f={};y=trim(c,h)
    for w in [0.,.1,.5]:
        fx=1.-c.v.copy();fx[k:h]=w;t=make(c,fx)
        x=e.simulate(y,t[:h+1],y.dist)
        np.testing.assert_allclose(x.nav[:k+1],c.baseline[:k+1],atol=1.e-6,rtol=0.)
        nav=x.nav[k:]/x.nav[k];r[w]=np.log(nav[-1]);f[w]=np.log(nav.min())
    d=r[.1]-r[0.];d=d if abs(d)>1.e-12 else 0.
    return dict(group=g,mi=i,month=e.MONTH[i],date=c.days[k],end=c.days[h],D=r[.5]-r[0.]+.5*(f[.5]-f[0.]),diff=d,event=int(d>0),**dict(zip(e.FEAT,feat)))
def run():
    plans=[]
    for g in SETS:
        c=context(g);c.baseline=e.simulate(c,c.original,c.dist).nav
        if g in ['BASE','S175']:
            ref=e.data.read('eu_nav')['S_BASE' if g=='BASE' else 'S_PLUS']
            np.testing.assert_allclose(ref,c.baseline,atol=1.e-6,rtol=0.)
        plans.append(c.details)
    save(pd.concat(plans),'selection')
    for n in ('159','175','191'):
        plan=pd.read_csv(O/f'plans_{n}.csv').query("market=='EU'")
        assert not plan.changed.any(), 'If F7 changes any European plan retrain that branch separately'
    jobs=[(g,i) for g in ['S175','S191'] for i in range(24,82)]+[('BASE',i) for i in (24,35,53,64,81)]
    with ProcessPoolExecutor(6) as pool:
        a=pd.DataFrame(pool.map(episode,jobs))
    z=a.query("group=='BASE'").set_index('mi');b=tr.inputs().query("market=='EU'").set_index('mi').loc[z.index]
    cols=['D','diff','event']+e.FEAT
    np.testing.assert_allclose(z[cols],b[cols],atol=1.e-11,rtol=0.)
    save(a,'episodes')
    print('ET56–58 episodes',len(a),flush=True)
if __name__=='__main__':run()
