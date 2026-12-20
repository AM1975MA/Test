"""ET180. Solo prezzi di chiusura antecedenti, piani ed indicatori D2 già congelati."""
import os,sys,copy,itertools,gzip,hashlib
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace as NS
HOME=Path(__file__).resolve().parent
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,str(HOME.parent/'et28'))
import core as C
import numpy as np,pandas as pd
MARK=C.M
SC=C.SC
U='U0000';E='E0000';S='E4444';W=['WF','WFD']
MAP=sorted({''.join(z) for z in itertools.product('04',repeat=4)}|{a*2+b*2 for a in '024' for b in '024'}|{'1111','3333'})
PESI=MAP+['PARI','DUE','CAP']
GRID=[a+f for a in 'UTFE' for f in PESI]
assert len(set(GRID))==104
def save(rows,name,prec='%.14g'):
    x=pd.DataFrame(rows)
    if name.endswith('.gz'):
        with (HOME/name).open('wb') as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=5) as z:
            x.to_csv(z,index=False,float_format=prec)
    else:x.to_csv(HOME/name,index=False,float_format=prec)
    return x
def check(name='inputs.sha256'):
    for l in (HOME/name).read_text().splitlines():
        h,s=l.split(maxsplit=1)
        with open(HOME/s,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,s
@lru_cache(None)
def dati(m):
    u,base,alt,dist=C.native(m)
    days=u.c.days
    ix=np.flatnonzero(u.c.q['events'] & (days>=C.et.BEGIN)&(days<C.et.END))
    assert len(ix)==dict(USA=58,EU=58,TR=78)[m]
    assert len(set(days[ix].to_period('M')))==58
    a=C.et.read(C.et.D/'piani.csv').query('market==@m').set_index('date').loc[days[ix]]
    assert (pd.to_datetime(a.known)<a.index).all() and (pd.to_datetime(a.prior)<a.index).all()
    return NS(m=m,u=u,days=days,ix=ix,base=base,alt=alt,dist=dist,fixed=np.full_like(dist,.055),a=a)
def stato(z,i,cl):
    u=z.u;k=z.ix[i]
    w=max(u.wa[k],1-u.wa[k])
    assert w in (.75,2/3,1-1/3) or abs(w-2/3)<1e-10
    j,h=u.ids[k,::(1 if u.wa[k]>.5 else -1)]
    assert j!=h and max(j,h)<u.cash and len(cl)>=k
    p=cl[k-64:k][:,[j,h]]
    r=np.diff(np.log(np.where(p>0,p,np.nan)),axis=0)
    r=r[np.isfinite(r).all(1)]
    cap=1.
    if len(r)>=42:
        v=r.std(axis=0,ddof=1)
        if v[0]>0:cap=min(1.,np.std(r@[w,1-w],ddof=1)/v[0])
        more=int(v[0]>v[1])
    else:more=1
    return (int(k),int(j),int(h),w,2*int(w>.7)+more,len(r),float(cap))
@lru_cache(None)
def stati(m):
    z=dati(m)
    return [stato(z,i,z.u.close) for i in range(len(z.ix))]
def piano(m,rule,seq=None):
    z=dati(m);names=z.u.c.q['tickers'];p=[]
    for i,(k,j,h,w,c,n,cap) in enumerate(stati(m)):
        f=rule[1:] if seq is None else seq[i]
        scale=1.
        if f=='PARI':v=.5
        elif f=='DUE':v=2/3
        elif f=='CAP':
            v=1. if n>=42 else w; scale=cap
        elif f=='0000':v=w
        else:v=w+(1.-w)*int(f[c])/4
        p.append(dict(market=m,rule=rule,date=z.days[k],known=z.a.iloc[i].known,prior=z.days[k-1],choice=f,
                      fav=names[j],other=names[h],state=c,n=n,orig=w,weight=v,scale=scale))
    return p
def nastro(m,rule,p=None,phase=0):
    z=dati(m);u=z.u
    if rule=='F7':return u.b['f7'][:u.n].copy(),z.fixed
    a='E' if rule in W else rule[0];con=a in 'ET'
    if p is None:p=piano(m,rule)
    ctx=copy.copy(u);ids=u.ids.copy()
    raw=np.zeros_like(z.base);scale=np.ones(u.n)
    for i,((k,j,h,w,c,n,cap),row) in enumerate(zip(stati(m),p,strict=True)):
        end=z.ix[i+1] if i+1<len(z.ix) else u.n
        t=row['weight'];raw[k:end,j]=t;raw[k:end,h]=1-t
        ids[k:end]=[j,h if t<1 else u.cash]
        scale[k:end]=row['scale']
    ctx.ids=ids
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(u.n)%5==phase)
    ctx.review[:u.c.start]=u.review[:u.c.start]
    trail=C.et.trail(ctx,con)
    t=raw*~(trail.visible & trail.state if con else trail.visible)
    one=((t>0).sum(1)==1)&((raw>0).sum(1)==2)
    if con:t[one]=np.minimum(.5,t[one])
    else:t[one]=.5*(t[one]>0)
    t*=u.factor[:,None];t*=scale[:,None];t[:,u.cash]=1.-t.sum(1)
    orig=z.alt if con else z.base
    t[:z.ix[0]]=orig[:z.ix[0]];t[-1]=orig[-1]
    assert t.min()>-1e-10 and np.max(abs(t.sum(1)-1))<1e-10 and ((t[:,:-2]>0).sum(1)<=2).all()
    if rule[1:]=='0000' and phase==0:np.testing.assert_allclose(t,orig,atol=1e-12,rtol=0.)
    return t,z.dist if a in 'EF' else z.fixed
def sim(m,r,sc,t,d):
    z=dati(m);c=z.u.c
    if r=='F7':
        c=copy.copy(c);c.q=c.q.copy();c.q['g']=z.u.b['g7'][:z.u.n].copy()
    x=C.simulate(c,t,d,sc)
    assert x.err<1e-7 and x.held.max()<=2 and x.i.max()<len(c.days)-1
    return x
def ante():
    check()
    rows=[];prefix=[];matrix=[]
    for m in MARK:
        z=dati(m);u=z.u
        for i,k in enumerate(z.ix):
            assert stato(z,i,u.close[:k])==stati(m)[i]
            cl=u.close.copy();cl[k:]=1e8
            assert stato(z,i,cl)==stati(m)[i]
        for rule in GRID:
            p=piano(m,rule);rows+=p;t,d=nastro(m,rule,p)
            matrix.append(dict(market=m,rule=rule,weights=hashlib.sha256(t.tobytes()).hexdigest(),stop=hashlib.sha256(d.tobytes()).hexdigest()))
        prefix.append(dict(market=m,events=len(z.ix),prefix=len(z.ix),shock=len(z.ix),minimum_n=min(x[5] for x in stati(m)),start=z.days[u.c.start],end=z.days[-1],error=u.err))
    save(prefix,'prefissi.csv');save(rows,'piani.csv.gz','%.17g');save(matrix,'matrici.csv')
    print(pd.DataFrame(prefix).to_string(index=False))
if __name__=='__main__':ante()
