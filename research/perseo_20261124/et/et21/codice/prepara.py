from geometria import D,O,M,save,K,returns,gruppi,sliding_window_view,product,np,pd,Path,lru_cache
import ctypes
from numpy.ctypeslib import ndpointer
lib=ctypes.CDLL(str(Path('cubo.so').resolve()))
lib.project.argtypes=[ndpointer(np.float64,flags='C_CONTIGUOUS'),ctypes.c_int,ctypes.c_int,ndpointer(np.float64,flags='C_CONTIGUOUS')]
lib.project.restype=None
def proj(x):
    x=np.ascontiguousarray(x,dtype=np.float64)
    assert x.ndim==2 and 1<=x.shape[1]<=21
    ans=np.empty(len(x));lib.project(x,x.shape[1],len(x),ans)
    return ans
def carica(m):
    with np.load(D/(m+'.npz')) as z:
        dt=pd.DatetimeIndex(z['dates']);nm=pd.Index(z['names'])
        assert dt.is_unique and nm.is_unique and dt.is_monotonic_increasing
        o,h,l,c,v=[z[k] for k in ['open','high','low','close','volume']]
    f=(l>0)&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&(v>0)
    with np.errstate(divide='ignore',invalid='ignore'):
        body=np.log(c/o)
        rs=np.sqrt(np.maximum(np.log(h/o)*np.log(h/c)+np.log(l/o)*np.log(l/c),0))
    return dt,nm,returns(c),np.where(f,body,np.nan),np.where(f,rs,np.nan),np.where((v>0)&(o>0),o,np.nan)
def piano(m,a):
    dt,nm,r,b,rs,o=a
    t=pd.read_csv(D/'esiti.csv.gz',dtype={'h':str},float_precision='round_trip').query("market==@m and date<'2026-11-01' and h=='M'")[['date','ticker','position','slot','end','valid','archive_fallback']].copy()
    i=dt.get_indexer(pd.to_datetime(t.date));j=nm.get_indexer(t.ticker);k=dt.get_indexer(pd.to_datetime(t.end))
    assert min(i)>=86 and min(j)>=0
    return t.assign(market=m,i=i,j=j,k=k,src='T00').reset_index(drop=True)
def esteso(m,a):
    dt,nm,r,b,rs,o=a
    mo=dt.to_period('M');starts=np.flatnonzero(~mo.duplicated())
    ok=np.isfinite(b)&np.isfinite(rs)&np.isfinite(r)
    cm=np.vstack([np.zeros((1,len(nm)),int),np.cumsum(ok,axis=0)])
    out=[];counts=[]
    for i,k in zip(starts[:-1],starts[1:]):
        if i<86:continue
        j=np.where(cm[i]-cm[i-86]==86)[0]
        counts.append([m,dt[i],len(nm),len(j),sum(np.isfinite(o[i,j])&np.isfinite(o[k,j]))])
        if not len(j):continue
        out.append(pd.DataFrame(dict(market=m,date=dt[i].strftime('%Y-%m-%d'),ticker=nm[j],i=i,j=j,k=k,end=dt[k].strftime('%Y-%m-%d'),src='Archivio')))
    save(pd.DataFrame(counts,columns=['market','date','all','history','both_open']),'copertura_'+m+'.csv')
    return pd.concat(out,ignore_index=True)
def window(x,g,n=86):
    return x[g.i.to_numpy()[:,None]+np.arange(-n,0),g.j.to_numpy()[:,None]]
def target(a,g):
    dt,nm,r,b,rs,o=a
    i,j,k=[g[t].to_numpy() for t in ['i','j','k']]
    t=window(r,g,21);g['trend']=np.nanmean(t,axis=1,where=np.isfinite(t));g['n21']=np.isfinite(t).sum(1)
    g['intensity']=abs(np.nansum(t,1))/np.maximum(np.linalg.norm(np.nan_to_num(t),axis=1),1e-14)
    g['recent']=np.sign(g.trend)*t[:,-3:].sum(1)
    g['same86']=np.isfinite(window(r,g)).all(1)&np.isfinite(window(b,g)).all(1)
    g['vol21']=np.nanstd(t,axis=1)
    g['length']=k-i
    g['mo']=g.date.str[:7]
    for name,l in [('M',k),('21',i+21),('5',i+5),('10',i+10)]:
        end=np.where((l>i)&(l<len(dt)),o[np.clip(l,0,len(dt)-1),j],np.nan)
        g['ret'+name]=end/o[i,j]-1
        if name=='M':
            g['late']=end/o[i+1,j]-1
    return g
def calc(win,dedup):
    s=win.shape[:-1];w=win.reshape(-1,21)
    out=np.full((len(w),2),np.nan)
    for ix,b in gruppi(np.isfinite(w)):
        if not b[-1] or b.sum()<17:continue
        u=2.**(np.arange(-20,1)[b]/7);u/=u.sum()
        v=w[ix][:,b];out[ix,0]=v@u
        z=-u.copy();z[-1]+=1;z/=np.linalg.norm(z)
        x=v*z;e=x.sum(1)
        if dedup:
            key=np.ascontiguousarray(x).view('V'+str(8*x.shape[1])).ravel()
            _,idx,back=np.unique(key,return_index=True,return_inverse=True)
            pr=proj(x[idx])[back]
        else: pr=proj(x)
        out[ix,1]=e*abs(e)-pr
    return out.reshape(*s,2)
signs=np.array(list(product([-1,1],repeat=3)))
def paths(W):
    past=W[:,-24:-3]
    v=np.nansum(past,1)/np.maximum(np.isfinite(past).sum(1),1)
    tails=v[:,None,None]+abs(W[:,-3:]-v[:,None])[:,None,:]*signs[None,:,:]
    tail=np.concatenate([W[:,None,-3:],tails],1)
    Y=np.concatenate([np.broadcast_to(W[:,None,-23:-3],(len(W),9,20)),tail],2)
    first=calc(sliding_window_view(W[:,:-3],21,axis=-1),False)
    last=calc(sliding_window_view(Y,21,axis=-1),True)
    return first,last
def main():
    Path('cache').mkdir(exist_ok=True)
    for m in M:
        a=carica(m);g=target(a,pd.concat([piano(m,a),esteso(m,a)],ignore_index=True))
        g['key']=g.groupby(['i','j'],sort=False).ngroup()
        u=g.drop_duplicates('key')
        assert (u.key.to_numpy()==np.arange(len(u))).all()
        save(g,'griglia_'+m+'.csv.gz')
        print(m,len(u),flush=True)
        for k in range(0,len(u),2000):
            W=window(a[2],u.iloc[k:k+2000]);p,q=paths(W)
            np.savez('cache/'+m+str(k)+'.npz',first=p,last=q)
        print(m,'ok',flush=True)
if __name__=='__main__':main()
