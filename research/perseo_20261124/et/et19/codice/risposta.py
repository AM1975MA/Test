from diagnosi import *
from esatta import proj
def semplice(W,window=21,exp=False):
    a=sliding_window_view(W,window,axis=-1)[:,-66:]
    h=np.ones(window) if not exp else 2.**(np.arange(-window+1,1)/7)
    weights=np.isfinite(a)*h;weights/=np.maximum(weights.sum(-1,keepdims=True),1.e-12)
    vv=(weights*np.nan_to_num(a)).sum(-1)
    w=weights.copy();w[:,:,-1]-=1
    e=(a[:,:,-1]-vv)/np.maximum(np.linalg.norm(w,axis=-1),1.e-10)
    bad=np.isnan(a[:,:,-1])|(np.isfinite(a).sum(-1)<np.ceil(.8*window));vv[bad]=np.nan;e[bad]=np.nan
    return vv,e*abs(e)
def mod(W):
    past=W[:,-24:-3]
    v=np.nansum(past,1)/np.maximum(np.isfinite(past).sum(1),1)
    signs=np.array(list(product([-1,1],repeat=3)))
    tails=v[:,None,None]+abs(W[:,-3:]-v[:,None])[:,None,:]*signs[None,:,:]
    paths=np.concatenate([W[:,None,-3:],np.broadcast_to(v[:,None,None],(len(W),1,3)),tails],1)
    return np.concatenate([np.broadcast_to(W[:,None,:-3],(len(W),10,W.shape[1]-3)),paths],2)
def run(W):
    # W avec six rendements historiques supplémentaires pour la variante à 27.
    paths=mod(W);sim0=simulate(W[:,-86:],0)
    def joint(v,r):
        mot=np.stack([v[:,0],r[:,0]],-1)
        return (mot,v[:,:,3:],r[:,:,3:])
    def recent(k,exp=False):
        a,b=semplice(paths.reshape(-1,W.shape[1]),k,exp)
        return a.reshape(len(W),10,66),b.reshape(len(W),10,66)
    v0,r0=recent(21)
    f={}
    for k in [10,15,20,21,22,27,'EXP']:
        v,r=recent(21,True) if k=='EXP' else recent(k)
        a=fase(joint(v,r),21);f['media'+str(k)]=a['netta']
        f['soloV'+str(k)]=fase(joint(v,r0),21)['netta']
        if k==21:
            for field in ['pura','modulo','tangente']:f['media_'+field]=a[field]
            f['media_U']=fase(joint(v,r),21,True)['netta']
            np.testing.assert_allclose(f['media21'],fase(sim0,21)['netta'],atol=2.e-11,rtol=0,equal_nan=True)
    sm=simulate(W[:,-86:])
    m,v,r=sm
    m1=m.copy();m1[:,:,1]=abs(m[:,:,5]);v1=np.sqrt(abs(r))
    f['assoluto']=fase((m1,v,v1),21)['netta']
    # Grado 0, proiezione esatta: stessa formula della parte D, pesi uniformi.
    def ign(x):
        flat=x.reshape(-1,21);out=np.full(len(flat),np.nan)
        for ix,b in gruppi(np.isfinite(flat)):
            if not b[-1] or b.sum()<17:continue
            q=-np.ones(b.sum())/b.sum();q[-1]+=1;q/=np.linalg.norm(q)
            a=flat[ix][:,b]*q
            c,back=np.unique(a,axis=0,return_inverse=True)
            out[ix]=(c.sum(1)*abs(c.sum(1))-proj(c))[back]
        return out.reshape(x.shape[:-1])
    g=sim0[0].copy()
    g[:,:,1]=ign(sliding_window_view(W[:,-86:],21,axis=-1))
    u=ign(sliding_window_view(paths[:,:,-23:],21,axis=-1))
    r=np.concatenate([np.broadcast_to(g[:,None,3:63,1],(len(W),10,60)),u],2)
    a=fase((g,sim0[1],r),21)
    f['media_D']=a['netta'];f['media_D_pura']=a['pura']
    return pd.DataFrame(f)
def main():
    d=rose().query("h=='5'");out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=d[d.market==m].copy().reset_index(drop=True);ix=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
        W=returns(cl)[ix[:,None]+np.arange(-92,0),j[:,None]]
        f=pd.concat([run(W[i:i+200]) for i in range(0,len(W),200)],ignore_index=True)
        out.append(pd.concat([g[K],f],axis=1));print(m,flush=True)
    u=pd.concat(out);save(u,'finestra.csv.gz')
    u['date']=u.date.dt.strftime('%Y-%m-%d');a,cov=esteso();a=a.merge(u,on=K,validate='m:1')
    for k in ['ampiezza','assoluto','media_U']:a[k+'_or']=a[k]*np.sign(a.trend)
    models=list(f.columns)+['ampiezza_or','assoluto_or','media_U_or']
    tt=[];bb=[]
    for scope,flag in [('ORIG',a.position>0),('Piano',a.slot.notna())]:
        c=cov[cov.scope==scope]
        x=a[flag&a.ok&a.valid].merge(c[['market','h','mo','match','separate','use']],on=['market','h','mo'],suffixes=('_orig',''),validate='m:1')
        x=x[x.use]
        for tag,test in [('comuni',x.match),('tutte',x.use),('separate',x.separate)]:
            parts=[];arr=[]
            for (m,h),g in x[test].groupby(['market','h']):
                v,z,ms=stats(g,models)
                parts.append(v.assign(scope=scope,sample=tag,market=m,h=h));arr.append(z)
            t=pd.concat(parts,ignore_index=True);tt.append(t)
            if tag=='comuni':
                s=np.concatenate(arr,axis=1);z=boot(t,s,6)
                bb.append(ci(t,z,6,'E'))
    save(pd.concat(tt),'tassi_E.csv');save(pd.concat(bb),'bande_E.csv')
    h=[]
    for k in [10,15,20,21,22,27,'EXP','lineare','quadratica']:
        if k in ['lineare','quadratica']:w=polinomio(np.ones(21,bool).tobytes(),1 if k=='lineare' else 2)[1][0]
        elif k=='EXP':w=2.**(np.arange(-20,1)/7);w=w/w.sum()
        else:w=np.ones(k)/k
        for p in (10,21,42):
            gain=w@np.exp(2j*np.pi*np.arange(1-len(w),1)/p)
            h.append(dict(window=k,P=p,gain=abs(gain),phase=np.angle(gain) if abs(gain)>1.e-8 else np.nan))
    save(pd.DataFrame(h),'guadagni.csv')
    print(pd.concat(bb).query("scope=='ORIG' and h in ['M','21']").pivot(index='model',columns=['h','market'],values='delta').round(3))
if __name__=='__main__':main()
