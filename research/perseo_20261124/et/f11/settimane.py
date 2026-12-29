"""F11. Stima settimanale su percorsi interni congelati e misure successive separate."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,eta
assert __debug__
P,L,A,U=map(Path,sys.argv[1:5])
U.mkdir(exist_ok=True,parents=True)
def stimare(days,hv,iv,cl):
    t=pd.DatetimeIndex(days)
    first=np.flatnonzero(~t.to_period('W-SUN').duplicated())
    h=first[(first>=64)&(first<len(t)-1)];v=h-1
    x=np.log(hv);y=np.log(iv);s=x-y
    def d(z,j):return z[v]-z[v-j]
    st=np.stack([d(x,5)>0,d(x,21)>0,d(s,5)>0,d(s,21)>0,d(s,63)>0,
          d(s,5)>s[v-5]-s[v-10],d(y,63)>0,eta(hv)[v]>=63],axis=1).astype(int)
    # Ogni coorte viene ammessa solo dopo l'orizzonte più lungo e cinque sedute.
    matured=(h[None,:]+27<=h[:,None]);n=matured.sum(1)
    nmax=n[-1]
    ids=h[:nmax]+1
    def pos(j):return (x[ids+j]>x[ids])&(s[ids+j]>s[ids])
    hist=np.c_[pos(5),pos(5)&pos(10),(y[ids+21]>y[ids])&(s[ids+21]<s[ids])].astype(float)
    hist=np.pad(hist,((0,len(h)-nmax),(0,0)))
    # Le chiusure sono troncate alla vigilia, i rendimenti mancanti non entrano nella media.
    a=cl[v]-cl[v-5];b=cl[v]-cl[v-21]
    def quota(x):
        c=np.isfinite(x);assert c.any(1).all()
        return (x>0).sum(1)/c.sum(1)
    w5,w21=quota(a),quota(b)
    std=np.lib.stride_tricks.sliding_window_view(np.diff(y),63)[v-63]
    news=np.c_[w5>.5,w21>.5,np.std(std[:,-21:],1)>np.std(std,1),np.nanstd(a,1)/np.sqrt(5)>np.nanstd(b,1)/np.sqrt(21)].astype(int)
    valid=n>=26;z=valid.nonzero()[0];f=np.zeros_like(hist)
    f[valid]=(matured[valid]@hist)/n[valid,None]
    def dist(a):
        u=a.sum(1)
        return u[:,None]+u[None,:]-2*(a@a.T)
    dm=dist(st);da=dist(news[:,:2]);dr=dist(news[:,2:])
    elapsed=(t[h].values[:,None]-t[h].values[None,:])/np.timedelta64(182,'D')
    # La moltiplicazione per la maschera precede il prodotto con gli esiti.
    pred=[]
    for fast in [0,1]:
        for d0 in [dm,dm+da,dm+dr,dm+da+dr]:
            w=matured*np.exp2(-d0-fast*elapsed)
            assert np.count_nonzero(np.triu(w))==0
            pred.append((w@hist+4*f)/(w.sum(1)[:,None]+4))
    ps=np.stack(pred,axis=1)
    loss=(ps[:,:,1:]-hist[:,None,1:])**2
    usable=matured&valid[None,:]
    sel=usable&(np.cumsum(usable[:,::-1],axis=1)[:,::-1]<=52)
    sz=sel.sum(1)
    risk=(sel@loss.reshape(len(n),-1)).reshape(len(n),8,2)/np.maximum(1,sz)[:,None,None]
    out=dict(h=h,giorno=t[h].strftime('%Y-%m-%d'),n=n,ultimo=np.where(n,h[np.maximum(0,n-1)]+22,-1),validi=sz,amp5=w5,amp21=w21)
    for i,tag in enumerate(['base','amp','risk','unite','base26','amp26','risk26','unite26']):
        for j,y0 in enumerate(['a','b','i']):out[tag+'_'+y0]=np.where(valid,ps[:,i,j],np.nan)
    for i,name in enumerate('abi'):out['freq_'+name]=np.where(valid,f[:,i],np.nan)
    for i,sig in enumerate([np.arange(8),np.array([0,4])]):
        best=risk[:,sig,:].min(1)
        win=sig[np.argmax(risk[:,sig,:]<=best[:,None,:]+1.e-12,axis=1)]
        win[sz<26]=0
        pi=ps[np.arange(len(n)),win[:,1],2];pa,pb=ps[np.arange(len(n)),win[:,0],:2].T
        yes=valid&(st[:,0]>0)&(st[:,2]>0)&(pb>f[:,1]+1.e-12)&(2*pb>=pa-1.e-12)
        piu=valid&(pi>np.maximum(.5,f[:,2])+1.e-12)
        tag='nuovo' if i==0 else 'lim'
        for k,r in zip(['a','b','i'],[pa,pb,pi]):out[tag+'_'+k]=np.where(valid,r,np.nan)
        out['rientro'+str(i)]=yes.astype(int);out['indice'+str(i)]=piu.astype(int)
        out['scelta_b'+str(i)]=win[:,0];out['scelta_i'+str(i)]=win[:,1]
    assert np.all(h[n>0]-out['ultimo'][n>0]>=5)
    for j in range(12):out['x'+str(j)]=np.c_[st,news][:,j]
    return pd.DataFrame(out)
def run(m):
    rows=[];cuts=[]
    groups=pd.read_csv(P/'W17/privato/universo.csv',keep_default_na=False).query('market==@m')
    ref=pd.read_csv(A/f'{m}_settimane.csv')
    with np.load(L/f'{m}_nav.npz') as prev, np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        days=prev['days'];mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        idx=pd.DatetimeIndex(raw['dates']).get_indexer(days)
        assert np.all(np.diff(idx)==1)
        np.testing.assert_array_equal(raw['names'],groups.ticker.values)
        cl=np.log(raw['close'][idx])
        for g in G:
            hv=prev[f'lungo_{g}_c1_H'];iv=prev[f'lungo_{g}_c1_I']
            keep=np.ones(len(groups),bool) if g=='FULL' else groups[g].to_numpy(bool)
            sub=np.ascontiguousarray(cl[:,keep])
            f=stimare(days,hv,iv,sub)
            old=ref.query('gruppo==@g')
            for k,j in [('h','h'),('n','n'),('base_a','pa'),('base_b','pb')]:
                np.testing.assert_allclose(f[k],old[j],rtol=0,atol=2e-14)
            for t in (36,48,72):
                b=mo[t]
                a=stimare(days[:b+1],hv[:b+1],iv[:b+1],sub[:b+1])
                pd.testing.assert_frame_equal(a,f.iloc[:len(a)],atol=3e-14,rtol=0.)
                cuts.append(dict(area=m,gruppo=g,taglio=t,revisioni=len(a),errori=0))
            h=f.h.to_numpy();ix=h+22<len(days);a=h[ix]+1
            X=np.log(hv);D=X-np.log(iv)
            rise=lambda n: (X[a+n]>X[a])&(D[a+n]>D[a])
            for k,y in zip('abi',[rise(5),rise(5)&rise(10),(iv[a+21]>iv[a])&(D[a+21]<D[a])]):
                f[k]=np.nan;f.loc[ix,k]=y.astype(float)
            f['fine']='';f.loc[ix,'fine']=pd.DatetimeIndex(days[a+21]).strftime('%Y-%m-%d')
            f.insert(0,'gruppo',g);f.insert(0,'area',m)
            rows.append(f)
    df=pd.concat(rows,ignore_index=True)
    df.to_csv(U/f'{m}_settimane.csv',index=False,float_format='%.16g')
    pd.DataFrame(cuts).to_csv(U/f'{m}_prefissi.csv',index=False)
    print(m,len(df),df.base_a.count(),flush=True)
for m in sys.argv[5:] or ['TR','USA','EU']:run(m)
