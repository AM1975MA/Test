"""ET208. Interfaccia per coppie giornaliere alla strategia UNICA ed allo stop adattivo.
Avvio dalla radice di ET207. Un solo flusso per processo. I due C++ sono quelli degli esperimenti originari.
"""
from pathlib import Path
import ctypes as ct, importlib.util, tempfile, subprocess
from functools import lru_cache
import numpy as np
import pandas as pd

spec=importlib.util.spec_from_file_location('broker208','et193/broker.py')
br=importlib.util.module_from_spec(spec);spec.loader.exec_module(br)
def build(source,fun):
    with tempfile.TemporaryDirectory() as td:
        lib=td+'/lib.so'
        subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',source,'-o',lib],check=True)
        return getattr(ct.CDLL(lib),fun)
fn=build('et207/conto.cpp','run_et196')
trail=build('et182/trail.cpp','targets')
i,p,d,s=ct.c_int,ct.c_void_p,ct.c_double,ct.c_int64
fn.argtypes=[ct.POINTER(br._Market),p,p,p,s,s,i,i,p,i,i,i,p,p,ct.POINTER(br._Fill),p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i,p,p,i]
fn.restype=i
trail.argtypes=[i]*5+[p]*10+[i]*4+[p]*2
trail.restype=None
q={k:np.ascontiguousarray(v) for k,v in np.load('tmp12/prices_TR.npz').items()}
dates=pd.DatetimeIndex(q['dates']);n=len(dates);names=q['tickers'];c=len(names)-2
years=(dates[-1]-dates[0]).days/365.2425
mo=np.flatnonzero(~dates.to_period('M').duplicated())
z=np.load('conto_TR/assi.npz')
assert np.array_equal(z['names'],names[:-2]) and np.array_equal(z['dates'],q['dates'])
z=np.load('conto_TR/barre.npz')
op,lo,hi,cl,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
pc=z['pc'];hist=z['med'];div=np.nan_to_num(div)
assert np.all((sp==1)|~np.isfinite(sp))
ok=(op>0)&np.isfinite(op)&(pc>0)
mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
def pad(a):return np.pad(a,((0,0),(0,2)))
limits=pad(np.floor(.01*hist));threshold=pad(.05*hist)
def make_book():
    a=q.copy()
    for k,v in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',lo),('observed',ok),('low_observed',ok)]:
        a[k]=q[k].copy();a[k][:,:c]=v
    b=br.Broker(a,q['bm'].item())
    confirm=b._buffers[2];confirm[:,:c]=np.where(np.isfinite(confirm[:,:c]),cl,np.nan)
    return b
book=make_book()
buf=(br._Fill*(8*n))();arr=np.ctypeslib.as_array(buf)
fixed=np.full((n,2),.055);zero=np.zeros(n,np.int32)
a=np.load('inputs/Perseo_F29/frozen/corrette/TR.npz')
offset=pd.DatetimeIndex(a['dates']).get_loc(dates[0]);assert offset>=127
assert np.array_equal(a['names'],names[:-2]) and np.array_equal(a['dates'][offset:offset+n],q['dates'])
close=a['close'];opening=a['open']
l=np.log(close);lr=np.diff(l,axis=0,prepend=np.nan)
mom=np.clip(np.log(opening[1:]/close[:-1]),-.1,.1)+np.clip(np.log(close[1:]/opening[1:]),-.1,.1)
test=np.array([r for r in range(1,301) if (r-1)%100>=70]+[0])
def cg(x):return ((x/10000.)**(1/years)-1)*100
@lru_cache(None)
def brake(ramo):
    assert ramo in ['A','C','P']
    file='workconto/dist_P.npy' if ramo=='P' else 'tmp12/'+ramo+'/dist_TR.npy'
    x=np.load(file)
    assert x.shape==(n,c+2) and x.dtype==float and np.all((x>=.055)&(x<=.12))
    return np.ascontiguousarray(x)
def corr(r):
    # r[D,63,2], sempre e solo i rendimenti delle sedute -63...-1.
    keep=np.isfinite(r).all(2);u,v=np.where(keep[...,None],r,0.).transpose(2,0,1)
    count=keep.sum(1);x=u.sum(1);y=v.sum(1)
    with np.errstate(divide='ignore',invalid='ignore'):
        rho=(count*(u*v).sum(1)-x*y)/np.sqrt((count*(u*u).sum(1)-x*x)*(count*(v*v).sum(1)-y*y))
    return np.where(count<45,np.nan,rho)
def weights(ix,pairs,pre,confirm,rho):
    k=offset+ix
    r=mom[k[:,None,None]-np.arange(64,1,-1)[None,:,None],pre[:,None,:]]
    good=np.isfinite(r).all(2)
    u=np.where(good[...,None],r,0.).sum(1)
    dif=u[:,0]-u[:,1]
    fav=np.where((good.sum(1)>=50)&(abs(dif)>=1.e-12),np.sign(dif),0)
    v=l[k[:,None]-1,pairs][:,None,:]-l[k[:,None,None]-np.array([22,64,127])[None,:,None],pairs[:,None,:]]
    change=v[:,:,0]-v[:,:,1]
    confirmed=np.isfinite(change).all(1)&((change[:,[0,2]]*fav[:,None])>0).all(1)
    w=np.where(confirmed,.5+.25*fav,np.where(fav==0,.5,np.where(fav>0,2/3,1/3)))
    reserve=(rho>=.80)&(~confirm)
    return np.column_stack((w,reserve))
def targets(ix,pairs,pre=None,confirm=None,info=None):
    assert np.asarray(ix).dtype.kind in 'iu' and np.asarray(pairs).dtype.kind in 'iu'
    ix=np.ascontiguousarray(ix,dtype='i8')
    pairs=np.asarray(pairs,dtype='i8')
    assert ix.ndim==1 and len(ix)>0 and ix[0]>=0 and ix[-1]<n-1 and (np.diff(ix)>0).all()
    assert pairs.shape==(len(ix),2) and (pairs>=0).all() and (pairs<c).all() and (pairs[:,0]!=pairs[:,1]).all()
    day=np.arange(ix[0],n)
    ids0=pairs[np.searchsorted(ix,day,side='right')-1]
    rho=corr(lr[offset+day[:,None,None]-np.arange(63,0,-1)[None,:,None],ids0[:,None,:]])
    mode=np.zeros(n,'u1');mode[ix[0]:]=rho<.7
    if info is None:
        pre=pairs if pre is None else np.asarray(pre,dtype=int)
        assert pre.shape==pairs.shape and np.all((pre>=0)&(pre<c))
        confirm=np.zeros(len(ix),bool) if confirm is None else np.asarray(confirm,bool)
        assert confirm.shape==ix.shape
        info=weights(ix,pairs,pre,confirm,rho[ix-ix[0]])
    info=np.asarray(info,float);assert info.shape==pairs.shape and np.isfinite(info).all()
    w=info[:,0];ids=np.ascontiguousarray(np.where((w<.5)[:,None],pairs[:,::-1],pairs))
    params=np.zeros((len(ix),4));params[:,1]=np.maximum(w,1.-w);params[:,3]=info[:,1]
    fill=np.empty((n,2),'i8');wt=np.empty((n,2))
    b=[ix,ids,params,q['C'],q['low_observed'],q['width'],q['recover'],np.zeros(4,'i4'),np.zeros(len(ix),'u1'),np.ones(len(ix))]
    assert all(x.flags.c_contiguous for x in b)
    trail(n,c+2,0,int(ix[0]),len(ix),*[x.ctypes.data for x in b],1,0,1,1,fill.ctypes.data,wt.ctypes.data)
    fill[:ix[0]]=c;wt[:ix[0]]=0.
    return fill,wt,mode
def simulate(ix,ids,w,mode,model,scenario,ramo):
    assert model in ('UNICA','U-A') and scenario in ('base','ritardo','costi','insieme','stress','P','caro')
    lag=int(scenario in ('ritardo','insieme'))
    impact=.003 if scenario in ('costi','insieme','caro') else .0015
    slip=.002 if scenario in ('costi','insieme') else .001
    maximum=scenario in ('stress','P')
    dist=brake(ramo) if model=='U-A' else fixed
    book._buffers[5][:]=mode
    out=np.zeros((4,n));cnt=np.zeros((3,n),np.int32)
    ac=np.zeros(n,np.int32);diag=np.zeros((n,13));fac=np.ones((n,3))
    schedule=np.zeros(n,'u1');schedule[ix]=1
    nt=fn(book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*[u//dist.itemsize for u in dist.strides],dist.shape[1]==2,0,q['g'].ctypes.data,2*lag,1,1,out.ctypes.data,cnt.ctypes.data,buf,zero.ctypes.data,schedule.ctypes.data,ac.ctypes.data,0,10000.,1,1.,.05,impact,slip,diag.ctypes.data,limits.ctypes.data if maximum else None,threshold.ctypes.data if scenario=='P' else None,None,fac.ctypes.data,0,None,None,0)
    assert 0<=nt<=len(arr) and nt==cnt[0].sum() and (out[0]>0).all(),nt
    nav=out[0];f=arr[:nt].copy()
    ii=f['id'];k=f['day'];qty=f['quantity'];st=f['stop']>0
    assert (ii<c).all() and (k<n-1).all() and ok[k,ii].all()
    assert np.all(abs(qty-np.rint(qty))<1e-7)
    if maximum:assert (qty<=limits[k,ii]+1e-7).all()
    expected=mark[k,ii].copy()
    line=pc[k[st],ii[st]]*(1-(.055 if model=='UNICA' else dist[k[st]-lag,ii[st]]))
    expected[st]=np.minimum(expected[st],line)*(1-slip)
    assert np.all(abs(f['price']-expected)<1e-7)
    amounts=qty*f['price']
    extra=np.where(qty<-threshold[k,ii]-1e-7,.005,0.) if scenario=='P' else 0.
    assert np.all(abs(1.+abs(amounts)*(impact+extra)-f['fee'])<1e-7)
    u,inv=np.unique(ii,return_inverse=True)
    ht=np.zeros((n,len(u)));np.add.at(ht,(k,inv),np.rint(qty));np.cumsum(ht,axis=0,out=ht)
    cash=10000-np.bincount(k,amounts+f['fee'],minlength=n).cumsum()
    assert np.all(ht>=0) and cash.min()>-1e-6
    px=book._buffers[0]['open']
    invested=(ht[:-1]*px[1:,u]).sum(1)
    er=abs(cash[:-1]+invested-nav[1:]).max()
    assert er<1e-5,er
    raw=nav[-1]
    nav[1:]+=np.cumsum((ht[:-1]*div[1:,u]).sum(1))
    ret=nav[mo[1:]]/nav[mo[:-1]]-1
    rec=dict(cagr=cg(nav[-1]),finale=nav[-1],calo=100*(1-nav/np.maximum.accumulate(nav)).max(),esposizione=100*(invested/nav[1:]).mean(),ordini=nt,stop=st.sum(),costi=f['fee'].sum(),blocchi=diag[:,2].sum(),dividendi=nav[-1]-raw,errore=er,eccedenze=(abs(qty)>np.nan_to_num(vol[k,ii])+1.e-7).sum(),volume_zero=(vol[k,ii]==0).sum(),senza_obs=(obs[k,ii]!=1).sum(),rotazione=(abs(amounts)/nav[k]).sum()/years,sharpe=ret.mean()/ret.std(ddof=1)*12**.5 if len(ret)>1 and ret.std()>0 else np.nan)
    return rec,nav,f
def run(ix,pairs,model='U-A',scenario='base',*,pre=None,confirm=None,ramo='A',info=None):
    return simulate(np.asarray(ix),*targets(ix,pairs,pre,confirm,info),model,scenario,ramo)
@lru_cache(None)
def legacy(ramo):
    assert ramo in ('A','C')
    a=np.load('tmp12/'+ramo+'/plans_TR_D.npz')
    ix=a['ix'];t=a['plan'][test];take=t[0,:,0]!=c
    return ix[take],t[:,take]
def storico(ramo='A',rep=90,model='U-A',scenario='base',*,freno=None):
    ix,t=legacy(ramo)
    return run(ix,t[rep,:,:2].astype(int),model,scenario,ramo=freno or ramo,info=t[rep,:,3:5])
