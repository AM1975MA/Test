from pathlib import Path
import os,sys,hashlib,copy,itertools,gzip,multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
D=Path(__file__).resolve().parent
OLD=D.parent/'et180'
for s in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[s]='1'
sys.path.insert(0,str(OLD))
import conti as T
import strategie as S
import numpy as np,pandas as pd
C=S.C
MARK,SC,U,E=S.MARK,S.SC,S.U,S.E
REF=[U,E,'E0013','E0414']; ALL=REF+['F7']
POL=['P','V','C','M','H']
LOCK='2024-01-01'
R=D/'_work';R.mkdir(exist_ok=True)
def inp(name,**kw):return pd.read_csv(D/name,float_precision='round_trip',**kw)
def save(t,name):
    f=pd.DataFrame(t)
    if name.endswith('.gz'):
        with (D/name).open('wb') as h,gzip.GzipFile(filename='',fileobj=h,mode='wb',mtime=0,compresslevel=5) as z:
            f.to_csv(z,index=False,float_format='%.17g')
    else:f.to_csv(D/name,index=False,float_format='%.17g')
    return f
def check(fname='inputs.sha256'):
    for l in (D/fname).read_text().splitlines():
        h,f=l.split(maxsplit=1)
        with (D/f).open('rb') as z:assert hashlib.file_digest(z,'sha256').hexdigest()==h,f
def pool(fn,jobs):
    for m in MARK:S.stati(m)
    with ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS','5')),mp_context=mp.get_context('fork')) as ex:
        return list(ex.map(fn,jobs,chunksize=2))
def periods(m):
    z=S.dati(m)
    return list(zip(z.ix,np.r_[z.ix[1:],z.u.n-1]))
# Per un solo nome si elimina il titolo azzerato anche dalla sorveglianza TRAIL.
def make(m,ref,changes=None,half=False):
    if ref=='F7':return S.nastro(m,ref)
    z=S.dati(m);u=z.u
    p=S.piano(m,ref)
    changes=set() if changes is None else set(changes)
    ctx=copy.copy(u);ids=u.ids.copy()
    raw=np.zeros_like(z.base);con=(ref!=U)
    for i,((k,j,h,w,c,n,cap),row) in enumerate(zip(S.stati(m),p,strict=True)):
        end=z.ix[i+1] if i+1<len(z.ix) else u.n
        t=row['weight']
        if i in changes:
            if half:t=.5
            else:j,h=h,j
        assert t>=.5 and row['scale']==1
        raw[k:end,j]=t;raw[k:end,h]=1-t
        ids[k:end]=[j,h if t<1 else u.cash]
    ctx.ids=ids
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(u.n)%5==0)
    ctx.review[:u.c.start]=u.review[:u.c.start]
    trail=C.et.trail(ctx,con)
    t=raw*~(trail.visible & trail.state if con else trail.visible)
    one=((t>0).sum(1)==1)&((raw>0).sum(1)==2)
    if con:t[one]=np.minimum(.5,t[one])
    else:t[one]=.5*(t[one]>0)
    t*=u.factor[:,None];t[:,u.cash]=1.-t.sum(1)
    orig=z.alt if con else z.base
    t[:z.ix[0]]=orig[:z.ix[0]];t[-1]=orig[-1]
    assert t.min()>-1e-10 and np.max(abs(t.sum(1)-1))<1e-10 and ((t[:,:-2]>0).sum(1)<=2).all()
    return t,z.dist if con else z.fixed
def trades(x):
    tr=C.fills(x).drop(columns='price')
    return tr[tr.date>=C.et.BEGIN].reset_index(drop=True)
def navfile(m,ref,sc,pol='REF'):return R/(m+'_'+ref+'_'+sc+'_'+pol+'.npy')
def control(m):
    z=S.dati(m);k=T.rangeidx(z)
    t0=inp(OLD/('ordini_'+m+'.csv.gz'),parse_dates=['date'])
    extra=[]
    for fn in ['eseguiti_00.csv.gz','eseguiti_01.csv.gz','eseguiti_stress.csv.gz']:
        ext=inp(OLD/fn)
        ext=ext[(ext.market==m)&ext.rule.isin(REF[2:])].copy()
        ext['date']=pd.to_datetime(ext.date.astype(str),format='%Y%m%d')
        extra.append(ext)
    t0=pd.concat([t0]+extra)
    n0=inp(OLD/'nav.csv.gz',parse_dates=['date']).query('market==@m')
    s0=inp(OLD/'sintesi.csv')
    rows=[]
    for ref in ALL:
        t,d=make(m,ref);t2,d2=S.nastro(m,ref)
        assert np.array_equal(t,t2) and np.array_equal(d,d2)
        for sc in SC:
            x=S.sim(m,ref,sc,t,d)
            v=x.nav[k[0]:];np.save(navfile(m,ref,sc),x.nav)
            h=t0[(t0.rule==ref)&(t0.scenario==sc)].reset_index(drop=True);a=trades(x)
            pd.testing.assert_frame_equal(h[a.columns],a,atol=1.e-7,rtol=0.)
            err_nav=np.nan
            if sc=='base':
                assert z.days[k[0]:].equals(pd.DatetimeIndex(n0.date))
                err_nav=np.max(abs(v-n0[ref].values));assert err_nav<1.e-7
            for period,i in [('tot',0),('ultimi34',2)]:
                q=s0[(s0.rule==ref)&(s0.market==m)&(s0.period==period)&(s0.scenario==sc)].iloc[0]
                g=T.segment(x,k[i],k[-1])
                for name in ['cagr','mdd','fees','nav0','nav1','orders','stops']:
                    assert abs(g[name]-q[name])<(1.e-7 if name in ['fees','nav0','nav1'] else 1.e-10),(m,ref,sc,name)
            rows.append(dict(market=m,ref=ref,scenario=sc,orders=len(a),nav_err=err_nav,account_err=x.err,notional_err=abs(a.notional-h.notional).max(),fee_err=abs(a.fee-h.fee).max()))
    return rows
if __name__=='__main__':
    check();S.check();S.check('congelato.sha256')
    tab=save(sum(pool(control,MARK),[]),'parita.csv')
    print(len(tab),tab.orders.sum(),tab.iloc[:,4:].max())
