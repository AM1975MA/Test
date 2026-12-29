"""Stime su sezione mensile. Le memorie usano solo le date già maturate."""
from pathlib import Path
import numpy as np,pandas as pd,sys,time
from indicatori import allarga,feature,on_reference,rank,state,performance
from criteri import G
assert __debug__
P,F,U=map(Path,sys.argv[1:4])
U.mkdir(exist_ok=True,parents=True)
base='RABVDX'
mods=[k+s for s in ('','_12','_reg') for k in base]+['Y','M','M0']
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
    hs=mo[:n]+1;xs=[];st=[];past=[];grams=[];rhs=[];inner=[];valid=[]
    idsall=[];scores=[];tops=[];coefs=[];dates=[];used=[];info=[];coverage=[];choices=[];gate=[];wch=[];votes=[];j=0;predict={}
    for t,h in enumerate(hs):
        v=off+h;dense,ex,raw,q=tab[t];ids=np.flatnonzero(ex&keep);local=dense[ids]
        x=on_reference(raw[ids],local); assert np.isfinite(x).all()
        st.append(state(log[v-127:v],bm,dense&keep))
        while j<t and hs[j]+26<=h:
            r=off+hs[j];assert r+21<=v-5
            old,yx=xs[j];out=log[r+21]-log[r];y=out[old];ok=np.isfinite(y);nn=ok.sum()
            if nn>10:
                z=yx[ok]-yx[ok].mean(0);past.append(j)
                grams.append(z.T@z/nn);rhs.append(z.T@rank(y[ok])/nn)
            if j in predict:
                ii,ss=predict[j];a=performance(out[ii],ss)[:,:2]
                if np.isfinite(a).all():inner.append(a);valid.append(j)
            j+=1
        xs.append((ids[local],x[local]))
        if len(past)<12:continue
        jt=np.array(past);s=np.asarray(st);diff=((s[jt]>=0)&(s[t]>=0)&(s[jt]!=s[t])).sum(1)
        age=(t-jt)/12;W=np.exp2(-np.stack([age*0,age,age+diff]));W/=W.sum(1,keepdims=True)
        a=(W@np.asarray(grams).reshape(len(jt),-1)).reshape(3,21,21)
        c=W@np.asarray(rhs);coef=np.zeros((18,21))
        for i,k in enumerate(cols):
            theta=np.linalg.solve(a[:,k][:,:,k]+.1*np.eye(len(k)),c[:,k,None])[:,:,0]
            coef[i::6,k]=theta
        p=(x@coef.T)*q[ids,None]
        val=np.mean(inner[-12:],axis=0) if inner else np.zeros((18,2));score=val.mean(1)
        def pick(ix):
            if len(inner)<6:return 0
            return next(i for i in ix if score[i]>=max(score[ix])-1e-12)
        w=[pick(np.arange(6)),pick(np.arange(18)),pick(np.array([0,6,12]))]
        go=[int(len(inner)>=6 and min(val[k])>0) for k in w[1:]]
        pred=np.column_stack([p,p[:,w]])
        pick2=ids[np.argsort(-pred,axis=0,kind='stable')[:2].T]
        assert keep[pick2].all()
        predict[t]=(ids,p)
        use=np.zeros(82,dtype=bool);use[valid[-12:]]=True
        ww=np.zeros((3,82));ww[:,jt]=W
        coverage.append(np.isfinite(raw[ids,9:]).sum(0))
        for ls,item in [(choices,w),(gate,go),(tops,pick2),(votes,val),(dates,t),(scores,pred),(idsall,ids),(coefs,coef),(used,use),(wch,ww)]:ls.append(item)
        info.append([len(jt),hs[jt[-1]]+21,h-hs[jt[-1]]-21,len(ids),min(len(inner),12),hs[valid[-1]]+21 if valid else -1])
    return dict(t=np.array(dates),h=hs[dates],ids=np.concatenate(idsall),ends=np.cumsum([0]+list(map(len,idsall))),score=np.concatenate(scores),
       coppie=np.array(tops),coef=np.array(coefs),audit=np.array(info),voti=np.array(votes),uso=np.array(used),selezione=np.array(choices),via=np.array(gate),pesi=np.array(wch),copertura=np.array(coverage))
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
        with np.load(F/f'{m}_{g}_fit.npz') as ref:
            for tag in ('ids','ends','h','t'):np.testing.assert_array_equal(z[tag],ref[tag])
            for i,j in [(0,0),(6,1),(12,3)]:np.testing.assert_array_equal(z['coppie'][:,i],ref['coppie'][:,j])
            error=abs(z['score'][:,[0,6,12]]-ref['score'][:,[0,1,3]]).max()
            assert error<1e-10
        cuts=0
        if g=='FULL':
            for n in (36,48,72):
                b=off+mo[n];l=log[:b];z0=train(banco(l,vol[:b],n),l,off,mo,keep,bm,n)
                for key,val in z0.items():np.testing.assert_array_equal(val,z[key][:len(val)])
                cuts+=1
        assert np.min(z['audit'][:,2])>=5 and np.all(z['audit'][:,5]+5<=z['h'])
        np.savez_compressed(U/f'{m}_{g}_fit.npz',**z)
        checks.append(dict(area=m,gruppo=g,revisioni=len(z['t']),n=len(z['ids']),margine=z['audit'][:,2].min(),tagli=cuts,scarto=error,**dict(zip(nomi,z['copertura'].sum(0)))))
        for r,(t,h) in enumerate(zip(z['t'],z['h'])):
            a,b=z['ends'][r:r+2];ix=z['ids'][a:b];pred=z['score'][a:b];tops=z['coppie'][r]
            common=dict(area=m,gruppo=g,t=t,giorno=str(days[h])[:10],attivo=z['via'][r,0],attivo0=z['via'][r,1])
            sel=z['selezione'][r];vt=z['voti'][r,sel[1]]
            scelte.append(dict(**common,n=b-a,ultimo=z['audit'][r,1],nvalidi=z['audit'][r,4],validato=z['audit'][r,5],Y=mods[sel[0]],M=mods[sel[1]],M0=mods[sel[2]],IC_passato=vt[0],qualita_passata=vt[1]))
            perf=np.full((len(mods),5),np.nan)
            if h+21<mo[-1]:perf=performance(log[off+h+21,ix]-log[off+h,ix],pred)
            for i,name in enumerate(mods):
                old=z['coppie'][r-1,i] if r else None
                esiti.append(dict(**common,modello=name,diversa=int(set(tops[i])!=set(tops[0])),cambio=int(set(tops[i])!=set(old)) if r else np.nan,
                     **dict(zip(['IC','qualita','coppia','primo','secondo'],perf[i]))))
        if g=='FULL' or g.endswith('B'):print(m,g,len(z['t']),error,round(time.time()-t0,1),flush=True)
    for k,data in [('audit',checks),('ranking',esiti),('scelte',scelte)]:pd.DataFrame(data).to_csv(U/f'{m}_{k}.csv',index=False,float_format='%.13g')
    print(m,'OK',flush=True)
if __name__=='__main__':
    for m in sys.argv[4:] or ['TR','USA','EU']:run(m)
