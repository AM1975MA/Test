"""F15. Finestre interne a origine mobile, etichette con embargo e decisioni settimanali."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import G,eta
assert __debug__
OBI='zgiu igiu durata rimbalzo forte zper zgain iper igain'.split()
ARM='ADLCERVWMX'
def calendario(days):
    first=np.flatnonzero(~pd.DatetimeIndex(days).to_period('W-SUN').duplicated())
    return first[(first>=64)&(first<len(days)-1)]
def ampiezza(e,groups,h):
    v=h-1;P=e['op'];ok=e['ok']&(e['vol']>0)&(P>0)
    out=[];counts=[];F=groups.astype(float).T
    for lag in (5,21,63):
        use=ok[v]&ok[v-lag];n=use@F;u=(use&(P[v]>P[v-lag]))@F
        # Quota positiva centrata e riscalata. In caso di platea vuota, segnale neutro.
        out.append(np.divide(u-.5*n,n,out=np.zeros_like(n),where=n>0)*4)
        counts.append(n.astype(int))
    return np.stack(out,2),np.stack(counts,2)
def stati(Z,I,H,h,amp):
    v=h-1;feat=[];sig=[]
    for y in (Z,I,H):
        l=np.log(y);r=np.diff(l)
        vol=np.maximum(.001,np.std(np.lib.stride_tricks.sliding_window_view(r,63)[v-63],axis=1,ddof=1))
        sig.append(.5*vol*np.sqrt(21))
        feat.extend([np.clip((l[v]-l[v-k])/(vol*np.sqrt(k)),-3,3) for k in (5,21,63)])
        feat.append(np.clip(np.log(vol/.01),-2,2))
        feat.append(np.minimum(eta(y)[v]/63.,2.))
    return np.column_stack((*feat,amp)),np.stack(sig,axis=1)
def obiettivi(Z,I,H,h,s):
    avail=h+22<len(I);out=np.full((len(h),9),np.nan)
    a=h[avail]+1;b=a+21;lim=s[avail]
    k=a[:,None]+np.array([5,10,15,21])
    weak=np.log(I[k]/I[k-21])< -lim[:,1,None]
    dur=np.cumprod(weak,axis=1).sum(1)
    forte=H[b]/H[a]>=1.1
    gain=1.+forte
    z=Z[a+5]/Z[a]-1;i=I[a+5]/I[a]-1
    out[avail]=np.column_stack((np.log(Z[b]/Z[a])< -lim[:,0],np.log(I[b]/I[a])< -lim[:,1],dur,
             (z>0)&(Z[a+10]>Z[a]),forte,np.maximum(0,-z),np.maximum(0,z)*gain,
             np.maximum(0,-i),np.maximum(0,i)*gain))
    return out
def fit(days,Z,I,H,amp):
    h=calendario(days);x,s=stati(Z,I,H,h,amp)
    n=len(h);targets=len(OBI)
    y=np.full((n,targets),np.nan);p=np.full((n,4,targets),np.nan);mse=np.full_like(p,np.nan)
    pred=y.copy();base=y.copy();rid=y.copy()
    sc=np.full_like(y,-1,dtype=int);sr=sc.copy()
    tot=np.zeros(n,int);nv=tot.copy();ultimo=np.full(n,-1)
    end=h+22;start=0
    for j,b in enumerate(h):
        stop=np.searchsorted(end,b-5,'right')
        if stop>start:
            assert end[stop-1]<=b-5
            y[start:stop]=obiettivi(Z[:b-4],I[:b-4],H[:b-4],h[start:stop],s[start:stop])
            start=stop
        tot[j]=stop
        if stop:ultimo[j]=end[stop-1]
        if stop<26:continue
        u=y[:stop];assert np.isfinite(u).all()
        avg=base[j]=u.mean(0)
        dif=(x[:stop]-x[j])**2
        rec=np.exp2((np.arange(stop)-j)/26.)
        for off,dist in [(0,dif[:,:15].mean(1)),(2,.5*(dif[:,:15].mean(1)+dif[:,15:].mean(1)))]:
            sim=np.exp2(-2*dist)
            for i,wt in enumerate((sim,sim*rec)):
                p[j,off+i]=(wt@u+4*avg)/(wt.sum()+4)
        valid=np.flatnonzero(np.isfinite(p[:stop,0,0]))[-52:];nv[j]=len(valid)
        if len(valid):mse[j]=np.mean((p[valid]-y[valid,None,:])**2,axis=0)
        for size,sel,val in [(2,sr,rid),(4,sc,pred)]:
            if len(valid)<13:val[j]=p[j,:size].mean(0)
            else:
                cost=mse[j,:size];idx=(cost<=cost.min(0)+1.e-12).argmax(0)
                sel[j]=idx;val[j]=p[j,idx,np.arange(targets)]
    return dict(h=h,x=x,s=s,p=p,base=base,pred=pred,rid=rid,scelta=sc,scelta_rid=sr,mse=mse,n=tot,nval=nv,ultimo=ultimo)
def flags(db):
    p,b=db['pred'],db['base'];x=db['x']
    ready=np.isfinite(p[:,0]);risk=p[:,0]>b[:,0]+1e-12;idx=p[:,1]>b[:,1]+1e-12
    persist=(x[:,6]<-.5)&(p[:,2]>=1.)
    costZ=(p[:,5]-p[:,6]>.003);costI=(p[:,7]-p[:,8]>.003)
    recovery=((x[:,0]>0)&(p[:,3]>=b[:,3]-1.e-12))|((x[:,10]>0)&(p[:,4]>b[:,4]+1.e-12))
    L=risk&persist;E=risk&costZ;W=idx&costI
    act=np.column_stack((p[:,0]>.50,risk,L,risk&idx,E,E&~recovery,persist,W,L&~recovery,W&~recovery))
    assert not act[~ready].any()
    return dict(zip(ARM,act.T))
def run(X,T,L,B,U,m):
    tab=pd.read_csv(X/'W17/privato/universo.csv');tab=tab[tab.market==m]
    with np.load(X/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:np.testing.assert_array_equal(raw['names'],tab.ticker)
    groups=np.r_[np.ones((1,len(tab)),bool),tab[G[1:]].to_numpy(bool).T]
    assert (groups[1::2]^groups[2::2]).all()
    with np.load(T/f'{m}_mercato.npz') as e:
        days=e['days'];mo=e['mo'];h=calendario(days)
        amp,cnt=ampiezza(e,groups,h)
    np.savez_compressed(U/f'{m}_ampiezza.npz',h=h,amp=amp,cnt=cnt)
    audit=[];rows=[]
    with np.load(L/f'{m}_nav.npz') as ctrl,np.load(B/f'{m}_nav.npz') as ref:
        for a in (ctrl,ref):np.testing.assert_array_equal(days,a['days'])
        for j,g in enumerate(G):
            H,I=[ctrl[f'lungo_{g}_c1_{k}'] for k in 'HI'];Z=ref[f'lungo_{g}_c1_Z']
            z=fit(days,Z,I,H,amp[:,j]);fg=flags(z)
            np.savez_compressed(U/f'{m}_{g}_fit.npz',**z)
            y=obiettivi(Z,I,H,h,z['s']);v=z['ultimo'];gap=np.where(v>=0,h-v,99999);assert gap.min()>=5
            cuts=0
            if g=='FULL':
                for c in [36,48,72]:
                    stop=mo[c]+1;ni=len(calendario(days[:stop]))
                    short=fit(days[:stop],Z[:stop],I[:stop],H[:stop],amp[:ni,j])
                    for k,u in short.items():np.testing.assert_array_equal(u,z[k][:len(u)])
                    cuts+=1
            ready=np.isfinite(z['pred'][:,0])
            audit.append(dict(area=m,gruppo=g,revisioni=len(h),emesse=ready.sum(),valutabili=(ready&np.isfinite(y[:,0])).sum(),
               margine=gap.min(),prima=str(days[h[ready][0]])[:10],minimo_platea=cnt[:,j].min(),tagli=cuts))
            for i,d in enumerate(h):
                a=dict(area=m,gruppo=g,t=int(np.searchsorted(mo,d,'right')-1),h=d,giorno=str(days[d])[:10],
                   ultimo=z['ultimo'][i],n=z['n'][i],fino=d+22,debole=int(z['x'][i,6]<-.5),**{k:int(v[i]) for k,v in fg.items()})
                for k,r in [('esito',y),('p',z['pred']),('base',z['base']),('rid',z['rid']),('scelta',z['scelta'])]:
                    for u,col in enumerate(OBI):a[k+'_'+col]=r[i,u]
                if d+22<len(Z):
                    for lab,val in [('Z',Z),('I',I),('H',H)]:a['r5_'+lab]=val[d+6]/val[d+1]-1
                rows.append(a)
    for k,data in [('audit',audit),('previsioni',rows)]:pd.DataFrame(data).to_csv(U/f'{m}_{k}.csv',index=False,float_format='%.15g')
    print(m,'OK',flush=True)
if __name__=='__main__':
    X,T,L,B,U=map(Path,sys.argv[1:6]);U.mkdir(exist_ok=True,parents=True)
    for m in sys.argv[6:] or ['TR','USA','EU']:run(X,T,L,B,U,m)
