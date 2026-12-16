"""One origin at a time. Never writes to the sealed registers or places an order."""
import argparse,hashlib
from base import *
sys.path.insert(0,str(H))
from forecast import predict,REL
S=K+['cutoff','known','fav','other','complete']+REL
Y=K+['end','days','common','first','rest','total']
def month_id(s):
    p=pd.Period(s,freq='M')
    assert str(p)==s
    return (p.year-2020)*12+p.month-1
def check_signals(t):
    assert set(t.columns)==set(S)
    assert not t.duplicated(['mi','market']).any() and not t.isna().any().any()
    assert set(t.market)<=set(M)
    assert (t.mi==t.month.map(month_id)).all()
    assert (t.date.str[:7]==t.month).all()
    for col in ['known','date','cutoff']:
        assert pd.to_datetime(t[col],format='%Y-%m-%d').dt.strftime('%Y-%m-%d').equals(t[col])
    assert (t.known<t.date).all() and (t.cutoff<t.date).all() and (t.fav!=t.other).all()
    assert np.isfinite(t[REL].values).all() and t.complete.eq(True).all()
    assert t.preference.between(.5,1).all()
def estimate_one(now,signals,mature):
    assert len(now)==1
    check_signals(now)
    i=int(now.mi.item())
    m=now.market.item()
    assert i==now.mi.item()
    assert (signals.mi<i-1).all() and (mature.mi<i-1).all()
    assert (mature.end<now.month.item()+'-01').all()
    assert not mature.duplicated(['mi','market']).any()
    joined=signals.merge(mature,on=K,how='outer',indicator=True,validate='one_to_one')
    assert (joined._merge=='both').all()
    return predict(i,pd.concat([signals,now],ignore_index=True),mature,single_market=m)
def test():
    f=get('signals',64)[S]
    y=get('segments')[Y]
    check_signals(f)
    # Three dates per market, multiple regimes. Compare to the sealed batch.
    ref=get('forecast')
    for i in [24,48,78]:
        for m in M:
            a=f[(f.mi==i)&(f.market==m)]
            one=estimate_one(a,f[f.mi<i-1],y[y.mi<i-1])
            target=ref[(ref.mi==i)&(ref.market==m)].reset_index(drop=True)
            pd.testing.assert_frame_equal(one,target,rtol=0.,atol=1.e-12)
    print('Nine one-market origin checks against historical forecasts passed')
def emit(path,history):
    parse=lambda p:pd.read_csv(p,float_precision='round_trip')
    now=parse(path)
    assert len(now)==1 and 84<=now.mi.item()<=107
    i=now.mi.item()
    f=get('signals',64)[S]
    y=get('segments')[Y]
    if history:
        d=parse(history)
        assert set(d.columns)==set(S+Y)
        assert d.mi.between(82,i-2).all() and not d.isna().any().any()
        assert (d.end>d.date).all() and (d.days>0).all() and (d.days%1==0).all()
        assert pd.to_datetime(d.end,format='%Y-%m-%d').dt.strftime('%Y-%m-%d').equals(d.end)
        assert d.common.isin([True,False]).all()
        assert np.isfinite(d[['first','rest','total']]).all().all()
        assert d.loc[d.days<=5,'rest'].abs().le(1e-10).all()
        np.testing.assert_allclose(d['first']+d.rest,d.total,atol=1.e-10,rtol=0.)
        check_signals(d[S])
        f=pd.concat([f,d[S]],ignore_index=True)
        y=pd.concat([y,d[Y]],ignore_index=True)
    output=estimate_one(now,f,y)
    digest=lambda file:hashlib.sha256(Path(file).read_bytes()).hexdigest()
    output['signal_sha256']=digest(path)
    output['history_sha256']=digest(history) if history else 'none'
    output['status']='unsealed'
    print(output.to_csv(index=False,float_format='%.17g'),end='')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    arg=argparse.ArgumentParser()
    group=arg.add_mutually_exclusive_group(required=True)
    group.add_argument('--test',action='store_true')
    group.add_argument('--signal')
    arg.add_argument('--history')
    a=arg.parse_args()
    if a.test:test()
    else:emit(a.signal,a.history)
