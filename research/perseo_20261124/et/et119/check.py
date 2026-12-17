"""Cross-check against sklearn and reconcile all inclusion identities."""
from freeze import *
from sklearn.metrics import roc_auc_score,average_precision_score
s=unpack('forecast_');o=unpack('outcome_')
a=s.merge(o,on=ID,validate='1:1')
assert len(a)==120814 and a.ok.eq(a.p.notna()).all()
assert a.p.dropna().between(0,1).all()
assert a.up.sum()==len(get('winners'))
assert not (a.up&a.dn).any() and not (a.up&~a.valid).any()
p=get('predictive_months');rows=[]
for (m,d),v in a[a.complete].groupby(K):
    assert v.f7.sum()==v.u109.sum()==2
    assert v.held.sum()<=2 and v.best.sum()>=1
    assert v.rep.sum()==v.position.max()
    assert v[v.rep].hist100.all()
    for key in ('all','rep'):
        h=v[v.valid&v.ok&(v.rep if key=='rep' else True)]
        j=p[(p.market==m)&(p.month==d[:7])&(p.universe==key)].iloc[0]
        if h.up.nunique()>1:
            assert abs(j.auc-roc_auc_score(h.up,h.p))<1e-12
            assert abs(j.ap-average_precision_score(h.up,h.p))<1e-12
        assert j.strong==h.up.sum()
    rows.append(dict(market=m,date=d,n=len(v),winners=v.up.sum(),best=v.best.sum()))
st=get('stages_monthly').set_index(['market','month','stage'])
for r in get('moves_monthly').itertuples():
    b=st.loc[r.market,r.month,r.source];c=st.loc[r.market,r.month,r.dest]
    assert b.up-r.lost+r.gained==c.up and r.kept+r.gained==c.up
    assert b.down-r.drop_down+r.add_down==c.down
    assert b.valid-r.removed+r.added==c.valid
assert len(rows)==len(p)//2
print('Audit OK',len(rows),'months',a.up.sum(),'winners')
