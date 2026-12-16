"""Frozen ET79–82 data and clocks. Nothing in Q or M5 is changed."""
from pathlib import Path
import numpy as np,pandas as pd,sys,zipfile,hashlib,os,gzip
H=Path(__file__).resolve().parent
P=H.parent; O=H/'out'; O.mkdir(exist_ok=True)
Q=Path(os.environ.get('ET79_Q',P/'inspect')).resolve()
sys.path[:0]=[str(Q/'prova'),str(Q/'studio')]
X=['ORIG','top2','top10','VOL','mom21','MOM','mom126','distance']
def carica(m):
    from rettifiche import carica as load
    from ranking import FIELDS
    assert FIELDS==X
    return load(m)
def choose(a,k):
    from ranking import choose as decide
    return decide(a,k)
from types import SimpleNamespace as NS
M=['USA','EU','TR']; D=['market','date']; ID=D+['ticker']
def save(v,k):
    z=pd.DataFrame(v)
    z.to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def pack(v,k):
    b=gzip.compress(v.to_csv(index=False,float_format='%.17g').encode(),mtime=0,compresslevel=6)
    if len(b)>485000:
        h=len(v)//2;pack(v.iloc[:h],k+'_a');pack(v.iloc[h:],k+'_b')
    else:(O/(k+'.csv.gz')).write_bytes(b)
def read(k):return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def unpack(k):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(k+'*.csv.gz'))],ignore_index=True)
def source(k):return pd.read_csv(Q/k,float_precision='round_trip',low_memory=False)
def archives():
    return [l.split() for l in (P/'et55/inputs.sha256').read_text().splitlines() if '_Q_' in l or '_M5_' in l]
def restore():
    assert len(archives())==2
    for digest,fn in archives():
        with (P/fn).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
        if '_Q_' in fn:
            with zipfile.ZipFile(P/fn) as z:
                for a in z.namelist():
                    if a.startswith(('inputs/','studio/','sviluppo/','strategia/','prova/')):
                        assert (Q/a).resolve().is_relative_to(Q)
                        z.extract(a,Q)
def panel():
    p=source('studio/risultati/p01_caratteristiche.csv.gz')
    assert all(not p.duplicated(D+[col]).any() for col in ['ticker','position','family'])
    assert all((p[f]<p.date).all() for f in ['prior','rank_known','plan_known'])
    assert np.isfinite(p[X]).all().all() and p.fresh.all()
    cat=source('inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz')
    p=p.merge(cat[['market','ticker','isin','macro','esposizione','gruppo']],on=['market','ticker'],how='left',validate='m:1')
    assert p.macro.notna().all()
    plan=source('strategia/risultati/regole_piani.csv').dropna(subset=['a']).sort_values(D)
    plan['native']=plan.groupby('market').date.shift(-1)
    plan=plan[~plan.duplicated(['market']+['date'])].copy()
    plan['month']=plan.date.str[:7]
    plan=plan.drop_duplicates(['market','month']).copy()
    plan['end']=plan.groupby('market').date.shift(-1)
    assert set(map(tuple,p[D].values))==set(map(tuple,plan[D].values))
    a=source('studio/risultati/r01_previsioni.csv.gz')
    assert a.cost_ok.all() and not a.duplicated(D+['action']).any()
    a=a[a.date<'2026-11-02'].sort_values(D+['action']).reset_index(drop=True)
    data={};meta=[]
    for m in M:
        raw=carica(m);num=pd.Index(raw['names']);day=pd.DatetimeIndex(raw['dates'])
        for dt,g in p[(p.market==m)&(p.date<'2026-11-02')].groupby('date'):
            v=plan[(plan.market==m)&(plan.date==dt)].iloc[0]
            assert dt>v.known and (pd.isna(v.end) or dt<v.end) and (pd.isna(v.native) or dt<v.native<=v.end)
            g=g.sort_values('position').reset_index(drop=True)
            assert np.array_equal(g.position,np.arange(1,len(g)+1))
            ix=pd.Index(g.ticker);ii=ix.get_indexer([v.a,v.b]);has=ii.min()>=0
            j=num.get_indexer(ix);assert j.min()>=0
            x=g[X].to_numpy(dtype=float)
            def ret(names,finish):
                if pd.isna(finish):return np.full(len(names),np.nan)
                ids=num.get_indexer(names);assert ids.min()>=0
                t=day.get_indexer([dt,finish]);assert t.min()>=0
                op=raw['open'][np.ix_(t,ids)];vol=raw['volume'][np.ix_(t,ids)]
                good=(np.isfinite(op)&np.isfinite(vol)&(op>0)&(vol>0)).all(axis=0)
                y=np.full(len(names),np.nan);y[good]=op[1,good]/op[0,good]-1
                return y
            y=ret(ix,v.end);yn=ret(ix,v.native)
            valid=np.isfinite(y);fit=len(g)>=20 and valid.mean()>=.8
            top=np.arange(10);u=np.unique(np.r_[top,ii]) if has else top
            sw=[]
            if has:
                for pos in top:
                    if pos in ii:continue
                    for s in [0,1]:
                        if g.cluster.iat[pos]!=g.cluster.iat[ii[1-s]]:sw.append((pos,ii[s]))
            z=a[(a.market==m)&(a.date==dt)].copy()
            if dt>='2022':
                assert z.action.iat[0]==0
                r=z.iloc[1:]
                pairs=list(zip(ix.get_indexer(r.challenger),ix.get_indexer(r.old)))
                if len(r):
                    assert pairs==sw and has and (r.weight>0).all()
                sw=pairs
            sw=np.asarray(sw,int).reshape(-1,2)
            ready=bool(has and len(sw) and valid[u].all() and fit)
            month=dt[:7];start=day.get_loc(dt)
            h=raw['close'][start-64:start,j].astype(float);h[h<=0]=np.nan
            flag=bool(g.archive_fallback.any())
            data[m,month]=NS(m=m,dt=dt,mo=month,end=v.end,native=v.native,g=g,x=x,ix=ix,ii=ii,has=has,selected=[v.a,v.b],u=u,
                y=y,yn=yn,V=valid,fit=fit,ready=ready,sw=sw,z=z,prev=str(g.prior.max()),arch=flag,h=h,
                held=ret([v.a,v.b],v.end))
            meta.append(dict(market=m,date=dt,month=month,prior=g.prior.max(),end=v.end,native=v.native,n=len(g),valid=valid.sum(),
                valid10=valid[:10].sum(),fit=fit,ready=ready,incumbents=has,swaps=len(sw),archive=flag,missing10='|'.join(ix[:10][~valid[:10]])))
    assert len(data)==246
    return data,pd.DataFrame(meta)
if __name__=='__main__':
    restore()
    db,meta=panel()
    print(meta.groupby(['market',meta.date<'2022'])[['fit','ready','archive']].sum())
