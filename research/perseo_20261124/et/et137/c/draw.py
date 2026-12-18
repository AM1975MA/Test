from pathlib import Path
import numpy as np,pandas as pd,hashlib,sys
sys.path.insert(0,'et137')
from lock import read
D=Path('et137/c')
B=1000
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def draw():
    f=read('forecast')
    a=f[f.ok&f.rep].reset_index(names='row')
    p=pd.read_csv('et137/pairs.csv')
    assert len(a)==58030 and not a.duplicated(['market','date','family_id']).any()
    for path in ['lock','b']:
        z=pd.read_csv('et132/'+path+'/orders.csv.gz')
        assert z.row.equals(a.row)
        a=a.merge(z,on='row',validate='1:1')
    assert (a.VOL==a.rep_vol).all()
    rng=np.random.Generator(np.random.PCG64(137003))
    log=[];pos=[];data={}
    for m in ['USA','EU','TR']:
        swaps=rng.choice([-1,1],(10,B)).astype('i1')
        for t,(d,g) in enumerate(a[a.market==m].groupby('date')):
            assert d[:7]==str(pd.Period('2022-01')+t)
            ids=g.row.values
            r=g.sort_values('R').head(10)
            i=r.sort_values('ORIG')
            q=p[(p.market==m)&(p.date==d)]
            assert np.array_equal(r.row,q.sort_values('R').sel) and np.array_equal(i.row,q.sort_values('I').sel)
            assert sorted(g.VOL)==list(range(1,len(g)+1))
            cell=((10*(g.VOL-1)//len(g))*100+np.floor((g.p+g.down)*50)).astype(int)
            def sample(pool,k):
                return pool[np.argpartition(rng.random((B,len(pool))),k-1,axis=1)[:,:k]]
            u=sample(ids,10)
            h=np.empty_like(u);cap=0;fixed=0
            for c in sorted(cell.loc[r.index].unique()):
                ix=np.flatnonzero(cell.loc[r.index].values==c)
                pool=ids[cell.values==c];k=len(ix);alt=len(pool)-k
                h[:,ix]=sample(pool,k)
                cap+=min(k,alt);fixed+=k*(alt==0)
                for j in ix:pos.append([m,d,j+1,c,k,alt])
            perm=r.row.values[np.argsort(rng.random((B,10)),axis=1)]
            for v in [u,h,perm]:assert (np.diff(np.sort(v),axis=1)>0).all()
            assert np.array_equal(np.sort(perm,axis=1),np.broadcast_to(np.sort(r.row),(B,10)))
            lookup=pd.Series(cell.values,index=ids)
            assert (lookup.loc[h.ravel()].values.reshape(B,10)==cell.loc[r.index].values).all()
            arr=[v.astype('<i4') for v in [ids,r.row.values,i.row.values,u,h,perm,swaps[t//6]]]
            log.append([m,d,len(ids),cap,fixed,(~np.isin(h,r.row)).sum()/B,*map(digest,arr)])
            data[m,d]=arr
    assert len(log)==174
    return data,pd.DataFrame(log,columns='market date N cap fixed turnover ids R I U H P S'.split()),pd.DataFrame(pos,columns='market date rank cell selected alternatives'.split())
if __name__=='__main__':
    data,log,pos=draw()
    log.to_csv(D/'lock.csv',index=False)
    pos.to_csv(D/'positions.csv',index=False)
    print(log[log.date>='2024'].groupby('market')[['cap','fixed','turnover']].mean())
