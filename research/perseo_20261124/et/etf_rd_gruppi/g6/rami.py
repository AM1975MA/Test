"""Esiti locali, con rientro e riconciliazione dei due ritardi di base."""
import sys
sys.path.insert(0,'g5')
from destinazione import *
D6=Path('g6priv')
def put(tab,name,priv=False):
    a=pd.DataFrame(tab)
    a.to_csv((D6 if priv else Path('g6'))/(name+'.csv'),index=False,float_format='%.12g')
    return a
def calendar(q,w):
    n=len(q);change=np.r_[True,np.any(q[1:]!=q[:-1],axis=1)]
    age=np.arange(n)-np.maximum.accumulate(np.where(change,np.arange(n),0))
    reset=change.copy();reset[64]=True
    j=np.arange(n)-np.maximum.accumulate(np.where(reset,np.arange(n),0))
    starts=np.flatnonzero((np.arange(n)>=64)&(j%5==0))
    h=starts[w[starts].sum(1)>0]
    end=np.r_[starts[1:],n][w[starts].sum(1)>0]
    assert np.all((end>h)&(end<=h+5))
    I=eplans(q)['I150']
    size=np.column_stack([np.minimum(.25,I[h,0]),np.minimum(.25,I[h,1])])
    prev=np.maximum(h-age[h]-1,0)
    return I,h,end,size,age[h],q[h,1]-q[prev,1]
def move(q,a,b,x):
    q[a:b,0]-=x;q[a:b,1]+=x
def branches(e,g):
    m=e['m'];ids,w,q,sim,audit,*_=ctx(e,g)
    I,h,end,size,age,last=calendar(q,w);n=len(q)
    ref=load(T/f'{m}_{g}_G5E.npz')
    eff=np.full((len(h),2,2,6),np.nan)
    for l,sc in enumerate(['c1','c2']):
        lag=l+1
        reg={k+lag:None for k in h if k+lag+10<n}
        y,o,*_=sim(sc,quote=I,store=reg)
        verify(y,o,ref[sc+'I150'],ref[sc+'I150o'])
        for i,t in enumerate(h):
            k=t+lag
            if k not in reg:continue
            val=dict(start=k,end=k+10,restore=reg[k])
            z,oo,*_=sim(sc,quote=I,**val)
            assert np.array_equal(z,y[k:k+11]) and np.array_equal(oo,o[(o['day']>=k)&(o['day']<k+10)])
            for j in range(2):
                if size[i,j]<=0:continue
                alt=I.copy();move(alt,t,end[i],size[i,j]*(1-2*j))
                r,v,*_=sim(sc,quote=alt,**val)
                assert r[0]==z[0] and r.min()>0
                eff[i,j,l]=[1.e4*np.log(r[-1]/z[-1]),1.e4*np.log(r[5]/z[5]),len(v)-len(oo),
                     1.e4*(v['fee'].sum()-oo['fee'].sum())/z[0],int(not np.array_equal(oo,v)),z[0]]
    assert np.array_equal(np.isfinite(eff[:,:,:,0]).all(2),(size>0)&(h[:,None]+12<n))
    np.savez(D6/f'{m}_{g}_rami.npz',h=h,end=end,size=size,age=age,last=last,eff=eff)
if __name__=='__main__':
    a=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            if not (D6/f'{m}_{g}_rami.npz').exists():branches(e,g)
            print(m,g,round(time.time()-a,2),flush=True)
