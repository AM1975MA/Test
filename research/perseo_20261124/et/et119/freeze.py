"""ET119. Reuse ET90 on all lines. No outcome-based changes to lists."""
import sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
from copy import copy
H=Path(__file__).resolve().parent;P=H.parent;O=H/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et90'))
import predict as old
from predict import z,M,quarter,ID,K
def save(df,key):
    pd.DataFrame(df).to_csv(O/(key+'.csv'),index=False,float_format='%.17g')
def get(k):return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def pack(d,name):
    b=gzip.compress(d.to_csv(index=False,float_format='%.17g').encode(),mtime=0)
    if len(b)>330000:
        n=len(d)//2
        pack(d.iloc[:n],name+'a');pack(d.iloc[n:],name+'b')
    else:(O/(name+'.csv.gz')).write_bytes(b)
def unpack(k):return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(k+'*.csv.gz'))],ignore_index=True)
def labels(t,raw,days,names):
    if not t.fit:return np.full(len(names),np.nan)
    k=days.get_indexer([t.dt,t.end]);assert k.min()>=0 and k[1]>k[0]
    op=raw['open'][k];v=raw['volume'][k]
    ok=((op>0)&(v>0)&np.isfinite(op)&np.isfinite(v)).all(axis=0)
    y=np.full(len(names),np.nan)
    y[ok]=op[1,ok]/op[0,ok]-1
    np.testing.assert_equal(y[names.get_indexer(t.ix)],t.y)
    return y
def make(t,raw,days,names,models,fam,plan):
    r=copy(t)
    r.names=t.ix.append(names[~names.isin(t.ix)])
    k=days.get_loc(t.dt)
    ii=names.get_indexer(r.names)
    r.window=raw['close'][k-64:k,ii].astype(float)
    r.fx,r.ok,r.obs,r.obs21=old.risk.features(r.window,t.n)
    r.X,r.longobs=old.features(r,raw,days,names)
    s=old.emit(r,models)
    np.testing.assert_allclose(s.p_up_extended[:t.n],old.emit(t,models).p_up_extended[:t.n],atol=1e-12,rtol=0)
    a=pd.DataFrame(dict(market=t.m,date=t.dt,ticker=r.names,month=t.mo,
        position=np.where(np.arange(len(ii))<t.n,np.arange(1,len(ii)+1),0),
        family_id=fam.loc[r.names].to_numpy(),ok=r.ok,p=s.p_up_extended,down=s.p_down_extended,
        pvol=s.p_up_vol,sign=s.extended,high_fallback=~np.isfinite(r.X[:,3])))
    h=raw['close'][k-127:k,ii]
    valid=np.isfinite(h)&(h>0)
    a['fresh']=valid[-1]
    a['hist100']=a.fresh&((valid[1:]&valid[:-1]).sum(0)>=100)
    a['u109']=a.ticker.isin([plan.origin_a,plan.origin_b])
    a['f7']=a.ticker.isin(t.selected)
    assert a.f7.sum()==a.u109.sum()==2
    assert set(t.selected)=={plan.a,plan.b} and plan.known<t.dt
    a['rep']=a.position.gt(0)
    assert a[a.rep].family_id.is_unique
    a['same_family']=a.family_id.isin(a.loc[a.rep,'family_id'])
    a['vol']=r.X[:,0]
    for v in ['p','vol']:
        a['rk_'+v]=a[v].rank(ascending=False,method='first').fillna(0).astype(int)
        a['rep_'+v]=a[v].where(a.rep).rank(ascending=False,method='first').fillna(0).astype(int)
    return a.drop(columns='vol')
def main():
    db=old.build();frozen=old.read('fits')
    plans=z.source('strategia/risultati/regole_piani.csv').set_index(K)
    base='inputs/Perseo_F29/frozen/'
    sys.path.insert(0,str(z.Q/base/'project/u92'))
    from bars import metadata
    clock=[];outputs=[];test=[]
    for m in M:
        raw=z.carica(m);days=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
        fam=metadata(m).family.loc[names]
        assert fam.notna().all()
        fids=pd.Series(pd.factorize(fam,sort=True)[0],index=names)
        hist=[t for t in db.values() if t.m==m]
        for t in hist:assert (fam.loc[t.ix].to_numpy()==t.g.family.to_numpy()).all()
        u109=z.source(base+'plans/'+m+'_U109.csv').set_index('date')
        times=[t for t in hist if t.dt>='2022']
        cache=[]
        for q in sorted({quarter(t.dt) for t in times}):
            past=[t for t in hist if isinstance(t.end,str) and t.end<q and t.fit]
            models,records=old.train(past,q)
            f=frozen[(frozen.market==m)&(frozen.cut==q)].reset_index(drop=True)
            pd.testing.assert_frame_equal(pd.DataFrame(records),f,check_dtype=False,atol=1e-10,rtol=1e-10)
            assert f['last'].max()<q
            prior=np.mean([(t.returns[t.V]>=.05).mean() for t in past])
            prev=[item for item in cache if isinstance(item[0].end,str) and item[0].end<q and item[0].fit]
            obs=[];est=[]
            for t,a in prev:
                y=labels(t,raw,days,names)[names.get_indexer(a.ticker)]-np.median(t.y[t.V])
                valid=np.isfinite(y)&a.ok
                e=y[valid]
                obs.append([(e>=.05).mean(),(e<=-.05).mean(),(abs(e)<.05).mean()])
                p,d=a.loc[valid,['p','down']].mean()
                est.append([p,d,1-p-d])
            n=len(prev)
            ratio=1+(np.mean(obs,axis=0)/np.mean(est,axis=0)-1)*n/(n+12) if n else np.ones(3)
            for t in times:
                if quarter(t.dt)!=q:continue
                plan=plans.loc[m,t.dt]
                assert [plan.origin_a,plan.origin_b]==u109.loc[t.dt,['a','b']].tolist()
                a=make(t,raw,days,names,models,fids,plan)
                x=a.p*ratio[0]
                a['cal']=x/(x+a.down*ratio[1]+(1-a.p-a.down)*ratio[2])
                a['freq']=prior
                assert (a.loc[a.ok,['p','cal','pvol','sign']].to_numpy()>=0).all()
                assert t.prev<t.dt and t.xday<t.dt
                cache.append((t,a));outputs.append(a)
                clock.append(dict(market=m,date=t.dt,month=t.mo,last_price=t.xday,cut=q,last_fit=f['last'].max(),n_cal=n,
                    last_cal=max([j.end for j,_ in prev],default=''),n=len(a),forecast=a.ok.sum(),n_rep=t.n,prior=prior,
                    up=ratio[0],down=ratio[1],mid=ratio[2],fallback=t.arch))
        print(m,len(cache),len(names),flush=True)
    full=pd.concat(outputs,ignore_index=True)
    ref=pd.read_csv(P/'et99/out/held.csv',float_precision='round_trip')
    b=full[full.f7].merge(ref[ID+['raw_up']],on=ID,validate='1:1')
    assert len(b)==348 and not full.duplicated(ID).any() and len(clock)==174
    np.testing.assert_allclose(b.p,b.raw_up,atol=1e-12,rtol=0)
    print('max diff',abs(b.p-b.raw_up).max())
    save(clock,'clock')
    pack(full.drop(columns=['freq','month']),'forecast_')
if __name__=='__main__':main()
