"""ET70. Derive event dates from frozen plans and orders of names, independently of prices."""
from base70 import *
C=engine()
root=Path(os.environ['ET64_ROOT'])
plans=pd.read_csv(root/'et12/dati/piani.csv')
rosa=pd.read_csv(root/'sviluppo/risultati/t00_rosa.csv')
s=old.prior('signals').merge(old.get('labels'),on=K+['preference'],validate='one_to_one')
def pair(r):
    return (r.a,r.b) if r.weight_a>=.5 else (r.b,r.a)
def cause(a,b):
    if a==b:return 'same'
    return ['reverse','one','two'][len(set(a)-set(b))]
def inputs(v,p,rank):
    # p and rank contain nothing later than this initial decision.
    assert p.date.max()==v.date and (p.known<p.date).all() and p.date.is_unique
    a=pair(p.iloc[-1])
    assert a==(v.fav,v.other) and v.known==p.known.iloc[-1] and v.cutoff<v.date and v.prior<=v.cutoff
    novelty=.5 if len(p)<2 else len(set(a)-set(pair(p.iloc[-2])))/2
    z=rank[rank.position.isin([1,2])]
    time=['rank_date','prior','rank_known','plan_known']
    available=sorted(z.position)==[1,2] and z.ticker.nunique()==2 and (z[time].notna() & z[time].lt(v.date)).all().all()
    mismatch=len(set(a)-set(z.ticker))/2 if available else .5
    assert v.complete and v.vol>0
    return dict(market=v.market,mi=v.mi,month=v.month,date=v.date,known=v.known,cutoff=v.cutoff,A=a[0],B=a[1],
        previous=p.date.iloc[-2] if len(p)>1 else '',rank_ok=available,rank_stamp=z[time].max().max() if available else '',
        fallback=bool(z.archive_fallback.any()),mismatch=mismatch,novelty=novelty,fragile=-abs(v.r21)/(v.vol*np.sqrt(21)))
def build():
    features=[];labels=[];events=[]
    for m in M:
        c=C.load(m);days=c.days.strftime('%Y-%m-%d')
        mask,ap=old.periods(m,c)
        p=plans[(plans.market==m)&(plans.date<days[-1])&plans.a.notna()&plans.b.notna()].sort_values('date')
        assert list(p.date)==list(days[c.ev]) and (p.known<p.date).all()
        assert list(p.groupby(p.date.str[:7]).first().date)==list(days[c.bound[:-1]])
        for i,v in enumerate(s[s.market==m].sort_values('mi').itertuples()):
            lo,hi=c.bound[i:i+2]
            assert v.date==days[lo] and v.end==days[hi] and i==v.mi
            features.append(inputs(v,p[p.date<=v.date],rosa[(rosa.market==m)&(rosa.date==v.date)]))
            a=(v.fav,v.other);b=a;stop=hi;kind='same';revs=0
            d=p[(p.date>v.date)&(p.date<v.end)]
            for r in d.itertuples():
                q=pair(r);j=days.get_loc(r.date)
                assert q==tuple(c.names[c.ids[j]])
                first=stop==hi and q!=a
                if first:stop=j;kind=cause(a,q)
                revs+=int(q!=b)
                events.append(dict(market=m,month=v.month,date=v.date,revision=r.date,known=r.known,
                    action=cause(b,q),first=first,from_A=b[0],from_B=b[1],to_A=q[0],to_B=q[1]))
                b=q
            for j in range(lo,hi):
                if tuple(c.names[c.ids[j]])!=a:break
            else:j=hi
            assert j==stop and v.event==days[stop] and bool(v.reset)==(stop<hi) and v.days==stop-lo and v.full_days==hi-lo
            labels.append(dict(market=m,mi=i,month=v.month,date=v.date,end=v.end,event=v.event,reset=int(stop<hi),kind=kind,
                reviews=len(d),changes=revs,days=v.days,full_days=v.full_days,lost=(hi-stop)/(hi-lo)))
    assert len(labels)==len(features)==246
    save(features,'signals');save(labels,'labels');save(events,'revisions')
    print(get('signals').groupby('market')[['rank_ok','fallback']].sum())
    a=get('labels').query('mi>=24')
    print(pd.crosstab(a.market,a.kind))
    print(a.groupby('market')[['reviews','changes','reset']].sum())
if __name__=='__main__':build()
