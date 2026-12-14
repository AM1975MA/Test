"""Trasformazioni causali su 105 chiusure che precedono il piano."""
from base import rose,qcode,prezzi,labels,G,M,HS,K,save,O,D
from fase import np,pd,sliding_window_view,calc,singolo,proietta,signs
from pathlib import Path
import warnings
RES=['r1','r3','r10','rforza','renergia']
SNAP=['D','Im','level','phaseY','I','T','soloR','sinLast','cosLast','quality']
MOVE=['muSin','muCos','stability','persistence','irregular','drift','dsmooth','stableD','resPhaseSin','resPhaseCos','resStab']
def circular(u,w):
    step=u[:,1:]*np.conj(u[:,:-1])
    wt=np.sqrt(w[:,1:]*w[:,:-1])
    ang=np.angle(step)
    valid=np.isfinite(ang)&(wt>0)
    wt=np.where(valid,wt,0); step=np.where(valid,step,0);ang=np.where(valid,ang,0)
    tot=wt.sum(1)
    ok=(valid.sum(1)>=5)&valid[:,-1]&(tot>1.e-12)
    z=(wt*step).sum(1)/np.where(ok,tot,np.nan)
    ss=np.clip(abs(z),0.,1.)
    a=(ang*wt).sum(1);b=(abs(ang)*wt).sum(1)
    per=np.where(ok,abs(a)/np.maximum(b,1e-14),np.nan)
    irr=np.where(ok,(abs(np.angle(step[:,1:]*step[:,:-1].conj()))*(wt[:,1:]*wt[:,:-1])).sum(1)/np.maximum((wt[:,1:]*wt[:,:-1]).sum(1),1.e-14),np.nan)
    return z,ss,per,irr,np.where(valid.all(1),ang.sum(1),np.nan)
def signal(W,base,lag):
    # W termina alla vigilia, lag misura lo spostamento verso il passato
    w=W[:,:W.shape[1]-lag]
    p=base[:,base.shape[1]-lag-66:base.shape[1]-lag-3]
    past=w[:,-24:-3]
    v=np.nansum(past,1)/np.maximum(np.isfinite(past).sum(1),1)
    tails=v[:,None,None]+abs(w[:,None,-3:]-v[:,None,None])*signs[None,:,:]
    tail=np.concatenate([w[:,None,-3:],tails],1)
    Y=np.concatenate([np.broadcast_to(w[:,None,-23:-3],(len(w),9,20)),tail],2)
    last=calc(sliding_window_view(Y,21,axis=-1),True)
    with np.errstate(invalid='ignore',divide='ignore'):
        t=singolo(p,last)
    rr=w[:,-21:];ct=np.isfinite(rr).sum(1)
    trend=np.nansum(rr,1)/np.maximum(ct,1)
    ok=(ct>=17)&(abs(trend)>1.e-12)&np.isfinite(w[:,-3:]).all(1)
    t.loc[~ok,:]=np.nan
    t['trend']=np.where(ok,trend,np.nan)
    return t
def phasegrid(ch):
    A=sliding_window_view(ch,63,axis=1)[:,::3]
    u,w,v,r=proietta(A[:,:,0],A[:,:,1],21)
    with np.errstate(divide='ignore',invalid='ignore'):ru=r/abs(r)
    return u,w,ru,v,r
def past_features(W):
    assert W.shape[1]==104
    win=sliding_window_view(W,21,axis=-1)
    ch=calc(win,False)
    u,w,ru,v,r=phasegrid(ch)
    z,ss,per,irr,dr=circular(u,w)
    rz,rss,*_=circular(ru,w)
    now,prev,older=[signal(W,ch,lag) for lag in (0,3,6)]
    t=now.copy()
    step=u[:,-1]*u[:,-2].conj()
    t['phaseY']=u[:,-1].imag;t['sinLast']=step.imag;t['cosLast']=step.real
    t['muSin']=z.imag;t['muCos']=z.real;t['stability']=ss
    t['resPhaseSin']=rz.imag;t['resPhaseCos']=rz.real;t['resStab']=rss
    t['persistence']=per;t['irregular']=irr;t['drift']=dr
    t['quality']=w[:,-1];t['D3']=prev.D;t['D6']=older.D
    a=np.stack([g.D for g in (now,prev,older)],axis=1)
    b=np.stack([g.weight for g in (now,prev,older)],axis=1)*[3,2,1]
    t['dsmooth']=(a*b).sum(1)/np.maximum(b.sum(1),1.e-15)
    t['stableD']=t.D*ss*per*t.quality
    t['margin']=np.where(t['shift']>1.e-12,np.degrees(np.arctan2(abs(t.D),abs(t.Im))),np.nan)
    t['recent']=W[:,-3:].sum(1)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        var=np.nanvar(W[:,-63:],axis=1)
        var=np.where((np.isfinite(W[:,-63:]).sum(1)>=50)&(var>1e-16),var,np.nan)
        R=ch[:,-10:,1];valid=np.isfinite(R).sum(1)>=8
        t['r1']=R[:,-1]/var;t['r3']=R[:,-3:].mean(1)/var
        t['r10']=np.where(valid,np.nanmean(R,axis=1)/var,np.nan)
        t['rforza']=np.where(valid,np.nansum(R,axis=1)/np.maximum(np.nansum(abs(R),axis=1),1e-16),np.nan)
        t['renergia']=np.where(valid,np.nanmean(abs(R),axis=1)/var,np.nan)
        t['e1']=(W[:,-1]-ch[:,-1,0])/np.sqrt(var)
        t['energiaV']=abs(v[:,-1])**2/var
        t['energiaR']=abs(r[:,-1])**2/var**2
        t['energy']=np.sqrt(t.energiaV*t.energiaR)
    t['R_ET20']=R[:,-1]; t['var63']=var
    return t,u,w,ch
def extract():
    d=rose();out=[];lst=[];lab=[];future=[]
    for m in M:
        g=d[d.market==m]; days,names,cl,op,vol=prezzi(m)
        i=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
        assert i.min()>105 and min(j)>=0 and (days[i-1]==g.prior).all()
        with np.errstate(invalid='ignore',divide='ignore'):
            logp=np.log(np.where(cl>0,cl,np.nan))
        W=np.diff(logp[i[:,None]+np.arange(-105,0),j[:,None]],axis=1)
        t,u,w,ch=past_features(W)
        t.index=g.index;out.append(t);lst.append((g.index,u,w))
        for h in HS:lab.append(labels(g,days,names,op,vol,h).assign(h=h))
        # La verifica del passo a +3 è isolata dalle variabili di addestramento.
        f=np.flatnonzero(i+2<len(days))
        add=np.diff(logp[i[f,None]+np.arange(-1,3),j[f,None]],axis=1)
        ex=np.column_stack([W[f,-20:],add])
        tail=calc(sliding_window_view(ex,21,axis=-1),False)
        past=np.concatenate([ch[f,-60:],tail],axis=1)
        nu=proietta(past[...,0],past[...,1],21)[0]
        real=np.angle(nu*u[f,-1].conj())
        o=np.where((op>0)&(vol>0),op,np.nan)
        k=days.get_indexer(g.next)
        rat=np.full(len(g),np.nan)
        for l,(ii,jj,kk) in enumerate(zip(i,j,k)):
            if kk>ii+1:
                # Ultima apertura del passato = vigilia, le due finestre non si toccano.
                v0=np.diff(np.log(o[ii-22:ii,jj])).std(ddof=1)
                v1=np.diff(np.log(o[ii:kk+1,jj])).std(ddof=1)
                if v0>0 and v1>0:rat[l]=v1/v0
        check=pd.DataFrame(index=g.index);check.loc[g.index[f],'futureAngle']=real;check['volRatio']=rat;future.append(check)
        print(m,len(g),t.D.count(),t.stability.count(),flush=True)
    t=pd.concat(out).sort_index(); x=pd.concat([d[K+['position','slot','prior','next']],t],axis=1)
    ref=pd.read_csv(D/'riferimento20.csv.gz',parse_dates=['date'],float_precision='round_trip')
    r=x.merge(ref,on=K,validate='1:1',suffixes=['','_old'])
    assert len(r)==len(ref)
    checks=[]
    for c in ['D','Im','weight','I','T','angle','soloR']:
        np.testing.assert_allclose(r[c],r[c+'_old'],atol=2e-10,rtol=0,equal_nan=True)
        checks.append(dict(field=c,n=len(r),maxabs=(r[c]-r[c+'_old']).abs().max()))
    save(pd.DataFrame(checks),'parita20.csv')
    u=np.empty((len(x),8),complex);w=np.empty((len(x),8))
    for ix,a,b in lst:u[ix]=a;w[ix]=b
    np.savez_compressed(O/'fasori.npz',u=u,w=w)
    save(x,'variabili.csv.gz')
    y=pd.concat(lab).sort_values(['h']+K)
    for h,z0 in y.groupby('h'):assert (z0.index==np.arange(len(d))).all()
    save(y,'esiti.csv.gz')
    save(pd.concat([d[K],pd.concat(future).sort_index()],axis=1),'diagnosi_futura.csv.gz')
    np.savez_compressed(O/'segnali.npz',Q=qcode(d))
if __name__=='__main__':extract()
