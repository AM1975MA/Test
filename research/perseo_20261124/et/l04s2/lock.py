"""Solo segnali, date e maschere. Avvio dalla directory madre."""
import pandas as pd,numpy as np,zipfile,io,glob
from pathlib import Path
from scipy.optimize import isotonic_regression
Path('priv2').mkdir(exist_ok=True)
Z=zipfile.ZipFile('inputs2/ETF/Perseo_ET201.zip')
Q=zipfile.ZipFile('raw/ETF/Perseo_Q_Ricerca_20261213.zip')
z=zipfile.ZipFile("inputs2/et174.zip")
def get(key):return np.load(io.BytesIO(Z.read('tmp201/'+key+'.npz')))
def read(name):return pd.read_csv(z.open(name),compression='gzip' if name.endswith('.gz') else None,float_precision='round_trip')
ref=read('et174/forecasts.csv.gz').set_index(['market','date','ticker'])
state=read('et174/training.csv').set_index(['m','cut'])
res=read('et130/lock/residui.csv').set_index(['market','cut'])
plans=read('et174/plans.csv').set_index(['m','date'])
f=pd.concat(pd.read_csv(p,float_precision="round_trip",usecols='market date ticker ok family_id rep position u109 f7 p down'.split()) for p in sorted(glob.glob('et119/out/forecast_*.csv.gz')))
f=f[f.ok&(f.date>='2024-01')].set_index(['market','date']).sort_index()
assert len(f)==55088
logs=[]
def rank(x,mask):
    v=np.broadcast_to(x,mask.shape)
    order=np.argsort(np.where(mask,v,np.inf),axis=1,kind='stable')
    rank=np.empty_like(order)
    np.put_along_axis(rank,order,np.arange(1,1+v.shape[1])[None,:],axis=1)
    return np.where(mask,rank,10**6)
for m in ['TR','EU','USA']:
    a=np.load('et172/'+m+'20.npy',mmap_mode='r')
    meta=np.load(f'final/meta{m}.npz')
    idx=np.flatnonzero(meta['first'])
    j=pd.DatetimeIndex(pd.read_csv('et172/train_'+m+'.csv').query('k==20').date)
    names=np.load(io.BytesIO(Q.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))['names']
    r=get('riduzione_'+m)
    mask=r['mask'][:91,0].astype(bool)
    rk=r['rankings']
    c=get('coppie_'+m+'_0')
    days=pd.DatetimeIndex(get('D2_'+m)['dates'])[c['ix']]
    assert j.isin(days).all()
    pairs=c['D'][:91,days.get_indexer(j),:2].astype(int)
    B=np.load(f'final/pred{m}20.npy',mmap_mode='r')[idx,9]
    assert ((B>=0)&(B<=1)).all()
    blocks=[];extra=[]
    for i,dt in enumerate(j.strftime('%Y-%m-%d')):
        loc=np.flatnonzero(a[idx,0]==24+i)
        loc=loc[np.argsort(names[a[idx[loc],2].astype(int)])]
        ix=idx[loc]
        ids=a[ix,2].astype(int)
        vol,R=a[ix,4],a[ix,11]
        assert (vol>0).all() and np.isfinite(vol+R).all()
        g=f.loc[m,dt].sort_values('ticker')
        assert np.array_equal(names[ids],g.ticker) and g.ticker.is_unique
        cut=pd.Period(dt,freq='Q').start_time.strftime('%Y-%m-%d')
        t=state.loc[m,cut]
        assert t.last_a<cut<=dt and t.last_param<cut and plans.loc[m,dt].known<dt
        A0=(g.p+g.down).values
        centers=np.arange(10)/10+.05
        h=np.clip(isotonic_regression(centers+t.weight*res.loc[m,cut].to_numpy()).x,0,1)
        A2=np.interp(A0,np.r_[0,centers,1],np.r_[0,h,1])
        refg=ref.reindex(pd.MultiIndex.from_product([[m],[dt],names[ids]]))
        np.testing.assert_allclose(np.c_[A0,A2],refg[['A0','A2']],atol=1e-12,rtol=0)
        valid=mask[:,ids]
        eligible=valid&(rk[i,ids]>=0)
        n=eligible.sum(1,keepdims=True)
        halves=(n+1)//2
        dec=(n+9)//10
        ra=rank(-A2,eligible)
        ro=rank(rk[i,ids],eligible)
        hi=ra<=halves;top=ro<=halves
        pair=(pairs[:,i,:,None]==ids).any(1)
        assert np.array_equal(pair[-1],g.f7) and np.array_equal(pair[-1],meta['f7'][ix])
        assert (pair.sum(1)==2).all() and not (pair&~valid).any()
        groups={'cat':valid,'common':eligible,'HH':hi&top,'HL':hi&~top,'LH':~hi&top,'LL':eligible&~hi&~top}
        for tag,k in [('A2',ra),('A0',rank(-A0,eligible)),('O',ro),('AO',rank(ra+ro,eligible)),('B',rank(-B[loc],eligible)),('V',rank(-vol,eligible))]:
            groups[tag+'_dec']=k<=dec
            groups[tag+'_10']=k<=10
        groups['O_pre']=rank(rk[i],mask&(rk[i]>=0))[:,ids]<=10
        groups['rep10']=rank(g.position.values,valid&g.rep.values)<=10
        groups['U109']=valid&g.u109.values
        groups['F7']=pair
        groups['R10']=rank(-R,ro<=20)<=10
        groups['RV10']=rank(-R/vol,ro<=20)<=10
        assert (n>=20).all()
        code=np.zeros_like(valid,dtype='uint32')
        for k,(tag,bits) in enumerate(groups.items()):
            assert not (bits&~valid).any()
            code|=bits.astype('uint32')<<k
        blocks.append(code)
        fam=pd.factorize(g.family_id)[0]
        assert fam.min()>=0 and np.array_equal(fam,pd.factorize(meta['family'][ix])[0])
        extra.append(np.c_[ix,ids,fam,vol,R,B[loc],A0,A2,rk[i,ids],g.position.values,np.full(len(ix),i)])
        logs.append([m,dt,cut,t.last_a,t.last_param,len(ids),n[-1,0],n.min(),(ra[-1]!=rank(-A0,eligible)[-1]).sum(),(groups['O_pre'][-1]).sum()])
    X=np.vstack(extra)
    assert np.array_equal(np.sort(X[:,0]),idx)
    np.savez_compressed('priv2/'+m+'.npz',X=X,fields='index id family vol R B A0 A2 orig pos month'.split(),bits=np.hstack(blocks),groups=list(groups),dates=j.strftime('%Y-%m-%d').to_numpy(str),names=names)
    print(m,len(X),X[:,10].max()+1,len(groups))
pd.DataFrame(logs,columns='market date cut last_a last_param eligible common min_common order_changes pre'.split()).to_csv('s2/chronology.csv',index=False)
