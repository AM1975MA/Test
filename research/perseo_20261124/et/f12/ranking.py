"""Stime su sezione mensile. Le memorie usano solo le date già maturate."""
from pathlib import Path
import numpy as np,pandas as pd,sys,time
from indicatori import allarga,feature,on_reference,rank,state,performance
from criteri import G
assert __debug__
P,F,B,U=map(Path,sys.argv[1:5])
from scipy.stats import rankdata
U.mkdir(exist_ok=True,parents=True)
mods=['R','K','X','C','CC','A','B','V','D','W']
nomi='acc5 acc21 eff21 beta63 resid21 vres63 vol5_63 corr21 volpos21 min21 asim63 tenuta63'.split()
cols=[np.arange(9)]+[np.r_[0:9,9+3*i:12+3*i] for i in range(4)]+[np.arange(21)]
def divide(a,b):
    return np.divide(a,b,where=np.abs(b)>1e-14,out=np.full_like(a,np.nan,dtype=float))
def cov(a,b):
    m=np.isfinite(a+b)
    aa=np.where(m,a,np.nan);bb=np.where(m,b,np.nan)
    u=aa-np.nanmean(aa,0);v=bb-np.nanmean(bb,0)
    return np.nansum(u*v,0),np.nansum(u*u,0),np.nansum(v*v,0),m.sum(0)
def bank(log,vol,bm):
    assert len(log)==len(vol)==127
    with np.errstate(invalid='ignore',divide='ignore'):
        den,ex,raw,q=allarga(log,feature(log))
        r=np.diff(log,axis=0)[-63:];u=r[-21:];b=r[:,bm,None]
        f5,f21,f63=map(lambda k:log[-1]-log[-1-k],(5,21,63))
        eff=divide(f21,np.abs(u).sum(0))
        c,_,v,n=cov(r,b);beta=np.where(n>=42,divide(c,v),np.nan)
        resid=f21-beta*f21[bm];sig=np.nanstd(r-b*beta,0)
        a=np.where(vol[-63:]>0,vol[-63:],np.nan);lv=np.log(a)
        flow=divide(np.nanmean(a[-5:],0),np.nanmean(a,0))-1
        flow[(np.isfinite(lv).sum(0)<42)|(np.isfinite(lv[-5:]).sum(0)<3)]=np.nan
        c,uu,vv,n=cov(u,np.diff(lv[-22:],axis=0))
        corr=np.where(n>=14,divide(c,np.sqrt(uu*vv)),np.nan)
        vv=np.where(np.isfinite(u),a[-21:],np.nan)
        vp=np.where(np.isfinite(vv).sum(0)>=14,divide(np.nansum(vv*(u>0),0),np.nansum(vv,0)),np.nan)
        bad=np.where(np.isfinite(u).sum(0)>=14,np.nanmin(u,0),np.nan)
        skew=divide(np.nanmean((r-np.nanmean(r,0))**3,0),np.nanstd(r,0)**3)
        skew[np.isfinite(r).sum(0)<42]=np.nan
        fail=(b<0)&np.isfinite(r);ten=np.where(fail.sum(0)>=7,divide((fail&(r>b)).sum(0),fail.sum(0)),np.nan)
        return den,ex,np.column_stack([raw,f5-f21*5/21,f21-f63/3,eff,beta,resid,sig,flow,corr,vp,bad,skew,ten]),q
def train(tab,log,off,mo,keep,bm,n=82):
    hs=mo[:n]+1; xs=[]; past=[]; grams=[]; rhs=[]; j=0
    idsall=[];scores=[];tops=[];coefs=[];dates=[];used=[];info=[];coverage=[]
    for t,h in enumerate(hs):
        v=off+h;dense,ex,raw,q=tab[t];ids=np.flatnonzero(ex&keep);local=dense[ids]
        x=on_reference(raw[ids],local);assert np.isfinite(x).all()
        while j<t and hs[j]+26<=h:
            r=off+hs[j];assert r+21<=v-5
            old,yx=xs[j];out=log[r+21]-log[r];y=out[old];ok=np.isfinite(y);nn=ok.sum()
            if nn>10:
                z=yx[ok]-yx[ok].mean(0);past.append(j);y=y[ok]
                order=np.argsort(-y,kind='stable')
                a,c=order[:2],order[2:]
                dd=z[a,None,:]-z[None,c,:]
                wt=(y[a,None]>y[None,c])*np.array([[2.],[1.]])
                dr=dd.reshape(-1,21);ww=wt.ravel()/max(1.,wt.sum())
                grams.append(np.stack([z.T@z/nn,dr.T@(dr*ww[:,None])]))
                labels=np.stack([rank(y),y>=np.log1p(.1),y<=np.log1p(-.1),y+np.minimum(y,0)])
                rhs.append(np.vstack([labels@z/nn,ww@dr]))
            j+=1
        xs.append((ids[local],x[local]))
        if len(past)<12:continue
        gram,delta=np.mean(grams,axis=0);obj=np.mean(rhs,axis=0)
        coef=np.zeros((6,5,21))
        for i,k in enumerate(cols):
            ridge=.1*np.eye(len(k))
            coef[i,:4][:,k]=np.linalg.solve(gram[np.ix_(k,k)]+ridge,obj[:4,k].T).T
            coef[i,4,k]=np.linalg.solve(delta[np.ix_(k,k)]+ridge,obj[4,k])
        p=(x@coef.reshape(-1,21).T).reshape(len(x),6,5)*q[ids,None,None]
        lead=p[:,:,4];tail=p[:,:,1]-p[:,:,2]
        common=(rankdata(lead,axis=0)+rankdata(tail,axis=0))/2
        score=np.column_stack([p[:,0,0],lead[:,0],tail[:,0],common[:,0],common])
        snd=score.copy();snd[:,[3,5,6,7,8,9]]=p[:,:,3]
        best=np.argmax(score,axis=0)
        pick=snd.copy();pick[best,np.arange(len(mods))]=-np.inf
        two=ids[np.column_stack((best,np.argmax(pick,axis=0)))]
        assert keep[two].all() and (two[:,0]!=two[:,1]).all()
        idsall.append(ids);scores.append(np.stack((score,snd),axis=2));tops.append(two)
        coefs.append(coef);dates.append(t);used.append(h)
        info.append((len(past),hs[past[-1]]+21,h-hs[past[-1]]-21,local.sum()))
        coverage.append(np.isfinite(raw[ids,9:]).sum(0))
    return dict(t=np.array(dates),h=np.array(used),ids=np.concatenate(idsall),score=np.concatenate(scores),
        ends=np.r_[0,np.cumsum(list(map(len,idsall)))],coppie=np.array(tops),coef=np.array(coefs),audit=np.array(info),copertura=np.array(coverage))

def run(m):
    t0=time.time()
    with np.load(F/f'{m}_mercato.npz') as z:days=z['days'];mo=z['mo'];bm=int(z['bm'])
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert np.all(np.diff(k)==1)
        off=k[0];log=np.log(raw['close'][:k[-1]+1]);vol=raw['volume'][:k[-1]+1];names=raw['names']
    groups=pd.read_csv(P/'W17/privato/universo.csv',keep_default_na=False).query("market==@m")
    np.testing.assert_array_equal(names,groups.ticker.values)
    def banco(l,v,n):return [bank(l[h-127:h],v[h-127:h],bm) for h in mo[:n]+off+1]
    tab=banco(log,vol,82);checks=[];esiti=[];scelte=[]
    for g in G:
        keep=np.ones(len(names),bool) if g=='FULL' else groups[g].to_numpy(bool)
        z=train(tab,log,off,mo,keep,bm)
        with np.load(B/f'{m}_{g}_fit.npz') as ref:
            for tag in ('ids','ends','h','t'):np.testing.assert_array_equal(z[tag],ref[tag])
            np.testing.assert_array_equal(z['coppie'][:,0],ref['coppie'][:,0])
            error=abs(z['score'][:,0,0]-ref['score'][:,0]).max()
            assert error<1e-10
        cuts=0
        if g=='FULL':
            for n in (36,48,72):
                b=off+mo[n];l=log[:b];z0=train(banco(l,vol[:b],n),l,off,mo,keep,bm,n)
                for key,val in z0.items():np.testing.assert_array_equal(val,z[key][:len(val)])
                cuts+=1
        assert np.min(z['audit'][:,2])>=5
        np.savez_compressed(U/f'{m}_{g}_fit.npz',**z)
        checks.append(dict(area=m,gruppo=g,revisioni=len(z['t']),n=len(z['ids']),margine=z['audit'][:,2].min(),tagli=cuts,scarto=error,**dict(zip(nomi,z['copertura'].sum(0)))))
        for r,(t,h) in enumerate(zip(z['t'],z['h'])):
            a,b=z['ends'][r:r+2];ix=z['ids'][a:b];pred=z['score'][a:b];tops=z['coppie'][r]
            common=dict(area=m,gruppo=g,t=t,giorno=str(days[h])[:10])
            scelte.append(dict(**common,n=b-a,train=z['audit'][r,0],ultimo=z['audit'][r,1],margine=z['audit'][r,2],densi=z['audit'][r,3]))
            perf=[{} for _ in mods]
            if h+21<mo[-1]:
                y=log[off+h+21,ix]-log[off+h,ix]
                ok=np.isfinite(y);rel=rankdata(y,nan_policy='omit')
                pos=np.searchsorted(ix,tops);ret=100*np.expm1(y[pos])
                ic=performance(y,pred[:,:,0])[:,0]
                for i,(l,r2) in enumerate(ret):
                    if np.isfinite(l+r2):
                        perf[i]=dict(IC=ic[i],primo=l,secondo=r2,coppia=(l+r2)/2,
                             rialzi=50*((ret[i]>=10).sum()),ribassi=50*((ret[i]<=-10).sum()),
                             esatti=50*np.isin(pos[i],np.argsort(-y,kind='stable')[:2]).sum(),
                             alto1=100*int(l>=10),basso2=100*int(r2<=-10),
                             qualita=100*((rel[pos[i]]-1)/(ok.sum()-1)).mean())
            for i,name in enumerate(mods):
                old=z['coppie'][r-1,i] if r else None
                esiti.append(dict(**common,modello=name,diversa=int(set(tops[i])!=set(tops[0])),cambio=int(set(tops[i])!=set(old)) if r else np.nan,**perf[i]))
        if g=='FULL' or g.endswith('B'):print(m,g,len(z['t']),error,round(time.time()-t0,1),flush=True)
    for k,data in [('audit',checks),('ranking',esiti),('scelte',scelte)]:pd.DataFrame(data).to_csv(U/f'{m}_{k}.csv',index=False,float_format='%.13g')
    print(m,'OK',flush=True)
if __name__=='__main__':
    for m in sys.argv[5:] or ['TR','USA','EU']:run(m)
