"""Reconcile decisions from raw past windows without importing the fitted model."""
from common import *
def verify(m):
    a=data(m)
    P=read('pred_'+m+'.csv');s=read('months_'+m+'.csv')
    R=pd.concat([read(p.name) for p in sorted(O.glob('ranks_'+m+'*.csv.gz'))],ignore_index=True)
    U=read('votes.csv.gz');L=read('direct_lock.csv')
    discrepancies=[];n=0
    for t,p in P.iterrows():
        if isinstance(p['last'],str):
            assert pd.Timestamp(p['last'])<MONTH[t].start_time
        assert p.cutoff<p.entry<p.exit
        if t<24 or p.eligible<30:continue
        f=R[R.month==p.month]
        u=U[(U.market==m)&(U.month==p.month)]
        d=L[(L.market==m)&(L.month==p.month)].iloc[0]
        np.testing.assert_array_equal(f.j,u.j)
        assert len(f)==p.eligible
        assert u.double_points.sum()==len(u)*(len(u)-1)
        for values,left,right in [(f.base,p.base_a,p.base_b),(f.rel,p.rel_a,p.rel_b),(u.double_points,d.da,d.db)]:
            if values.name!='double_points':assert abs(values.mean()-.5)<1e-10
            order=sorted(zip(values,f.j),key=lambda q:(-q[0],a.n[q[1]]))
            i=order[0][1];j=next(j for _,j in order if a.f[j]!=a.f[i])
            assert (left,right)==(a.n[i],a.n[j])
        cut=a.d.get_loc(p.entry)
        # Reconstruct a subset of rows of the all-pairs table by direct comparison
        j=f.j.to_numpy()
        c=a.c[:cut][-22:,j]
        delta=np.log(c[1:]/c[:-1])
        for h in np.unique([0,len(j)//2,len(j)-1,np.where(a.n[j]==d.da)[0][0]]):
            q=delta[:,h,None]-delta
            assert np.isfinite(q).sum(0).min()>=17
            points=int(np.sign(np.nansum(np.sign(q),axis=0)).sum())+len(j)-1
            assert points==u.double_points.iloc[h]
            n+=1
        if d.fav in a.n[j] and d.other in a.n[j]:
            ids=pd.Index(a.n[j]).get_indexer([d.fav,d.other])
            x=delta[:,ids[0]]-delta[:,ids[1]]
            v=np.nanmean(np.sign(x));discrepancies.append(abs(p.freq-v))
            assert np.sign(v)==d.direct
    assert max(discrepancies)<1e-12
    print(m,'checked rows',n,'max error relative frequency',max(discrepancies),
          'scored pairs',int(s.scored.sum()),'dates',s.usable.sum())
def confirm():
    check()
    for m in M:verify(m)
    x=read('months01.csv');c=read('cells.csv.gz')
    assert len(c)==25*len(x)
    assert np.max(np.abs(x.W-x.L-x.WL))<1e-10
    assert np.max(np.abs(x.continuous-x.discrete-x.WL))<1e-10
    assert len(read('bands.csv'))==27*6
    print('cell partitions',len(x),'bands',len(read('bands.csv')))
if __name__=='__main__':confirm()
