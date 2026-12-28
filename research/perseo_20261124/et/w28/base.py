"""Generatore comune W28. Dalla radice contenente W23 e gli ingressi preparati."""
import os,sys,inspect
from pathlib import Path
assert __debug__
root=Path.cwd()
sys.path.insert(0,str(root/'W23'))
import conti23 as W
from conti23 import K,A,C,U,M,P,conto,model,groups,layers,np,pd,mp,stress,same
from scipy.stats import rankdata
out=root/'W28/privato'
q23=root/'W23/privato'
controls={'D':'D_I','X':'XD101_I','R':'R','R010':'R010'}
test=['F','B','C','V','G','M','Q','T','L','A','J','N']
# Identico al motore W19. Per le miscele il ciclo sulle due gambe
# accumula anche terza e quarta gamba, un solo ordine per strumento.
src=C.s
assert src.count('for i in (0,1):')==1
assert src.count("ids.shape==w.shape==(n,2)")==1
src=src.replace("ids.shape==w.shape==(n,2)","ids.shape==w.shape and ids.shape in ((n,2),(n,4))")
env=dict(conto.__dict__)
exec(src.replace('for i in (0,1):','for i in range(ids.shape[1]):'),env)
sim=env['simula']
def run(m,plan,start,end,sc='base',audit=False):
    ids,w,mode,br,cap,shock=plan
    assert ids.shape==w.shape and ids.shape[1] in (2,4)
    lag,bp,slip,volume=stress[sc];dist=A.Dist(m,br)
    v,f,limit=sim(m,ids,w,mode,dist,cap,start,end,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock)
    if audit:
        er,cash=C.check(m,start,end,v,f,dist,1,lag,bp,slip,volume,m=='TR')
        return v,f,limit,er,cash
    return v,f
def setup():
    C.raw={m:C.pre(m) for m in M}
    W.orig={m:conto.carica(m)['dist'] for m in M}
    K.feats={}
    for m in M:
        z=model.market(m)
        same(P.allcat.loc[P.allcat.market==m,'ticker'].to_numpy(),z.q['tickers'][:-2])
        _,l,_,o=C.raw[m]
        starts=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        K.feats[m]=[P.feature(l[h-127:h]) for h in starts]
def select(g):
    for m in M:W.selectdist(m,W.orig[m])
    pp,old=K.extract(g)
    with np.load(q23/f'distanze/{g}_I.npz') as x:
        for m in M:W.selectdist(m,x[m])
    pred=model.train(('NO_CLUSTER',0))
    with np.load(q23/f'{g}_s11.npz') as f:same(f['I'],pred)
    return pp,pred
def core(g,m,pp,pred):
    z=model.market(m);n=z.n;d=z.days;en=n-1
    mo=np.flatnonzero(~d.to_period('M').duplicated());start=mo[48];init=mo[27]
    keep=U[f'{g}_{m}_B']
    p=pp[m];lib=C.getlib(m,p,pred)
    same(keep,np.ones(z.cash,bool) if g=='FULL' else P.allcat.loc[P.allcat.market==m,g].to_numpy(bool))
    D,R,F,R0=W.form(m,p,pred,keep)
    with np.load(q23/f'{g}_{m}.npz') as prev:scale=prev['scala_I']
    X=W.scale(F,scale)
    return z,mo,keep,lib,dict(D=D,X=X,R=R,R010=R0,F=F)
def verify(g):
    pp,pred=select(g)
    q=K.s11(g,pred)
    rec=[]
    for m in M:
        z,mo,keep,lib,plans=core(g,m,pp,pred)
        timing=K.ridge(m,pp[m],keep)
        st=mo[48];en=mo[-1]
        with np.load(q23/f'{g}_{m}.npz') as prev:
            for tag,key in controls.items():
                plan=plans[tag]
                for lab,x in zip(A.fields,plan):same(x[st:en],prev[key+'_'+lab])
                for sc in stress:
                    name=key+('' if sc=='base' else '_'+sc)
                    v,f,lim,err,cash=run(m,plan,st,en,sc,True)
                    same(prev[name],v);same(prev[name+'_ord'],f)
                    assert keep[f['id']].all()
                    rec.append([g,m,tag,sc,len(f),err,min(k[1] for k in timing.values()),len(q)])
            fv,ff=run(m,plans['F'],mo[27],mo[80])
            same(fv,prev['fv_I']);same(ff,prev['ff_I'])
    print(g,flush=True)
    return rec
def launch(fn,gs=groups):
    setup()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        return pool.map(fn,gs,chunksize=1)
if __name__=='__main__':
    items=launch(verify)
    f=pd.DataFrame(sum(items,[]),columns='gruppo area modello scenario ordini erroreNAV embargo verifiche_S11'.split())
    assert len(f)==1116 and f.embargo.min()>=5
    f.to_csv(out/'repliche.csv',index=False)
    print('W23',len(f),f.ordini.sum(),f.erroreNAV.max(),f.embargo.min())
