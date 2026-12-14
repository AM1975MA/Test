from risposta import *
def process(W):
    y=mod(W)
    def calc(win,half):
        s=win.shape[:-1];w=win.reshape(-1,21)
        out=np.full((len(w),3),np.nan)
        for ix,b in gruppi(np.isfinite(w)):
            if not b[-1] or b.sum()<17:continue
            u=2.**(np.arange(-20,1)[b]/half);u/=u.sum()
            v=w[ix][:,b];out[ix,0]=v@u
            z=-u.copy();z[-1]+=1;z/=np.linalg.norm(z)
            bvec=v*z;err=bvec.sum(1);out[ix,1]=err*abs(err)
            if half==7:
                unique,back=np.unique(bvec,axis=0,return_inverse=True)
                out[ix,2]=out[ix,1]-proj(unique)[back]
        return out.reshape(*s,3)
    tab={}
    for half in [5,7,10]:
        m=calc(sliding_window_view(W,21,axis=-1),half)
        f=calc(sliding_window_view(y[:,:,-23:],21,axis=-1),half)
        def last(k):return np.concatenate([np.broadcast_to(m[:,None,3:63,k],(len(W),10,60)),f[...,k]],axis=-1)
        for k in ([1,2] if half==7 else [1]):
            z=fase((m[:,:,[0,k]],last(0),last(k)),21)
            for name in ['netta','pura','modulo','tangente','grezza','livello']:
                tab['exp'+str(half)+('_D_' if k==2 else '_')+name]=z[name]
    return pd.DataFrame(tab)
def main():
    d=rose().query("h=='5'");out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=d[d.market==m].copy().reset_index(drop=True);ix=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
        W=take(returns(cl),ix,j)
        f=process(W)
        out.append(pd.concat([g[K],f],axis=1));print(m,flush=True)
    u=pd.concat(out);save(u,'esponenziale.csv.gz');u['date']=u.date.dt.strftime('%Y-%m-%d')
    alt=pd.read_csv(O/'finestra.csv.gz',float_precision='round_trip')[K+['mediaEXP']]
    check=u.merge(alt,on=K,validate='1:1')
    np.testing.assert_allclose(check.exp7_netta,check.mediaEXP,atol=1.e-10,equal_nan=True)
    a,cov=esteso();a=a.merge(u,on=K,validate='m:1')
    models=list(f.columns)
    tt=[];bb=[];ann=[];test=[]
    for scope,flag in [('ORIG',a.position>0),('Piano',a.slot.notna())]:
        c=cov[cov.scope==scope]
        x=a[flag&a.ok&a.valid].merge(c[['market','h','mo','match','separate','use']],on=['market','h','mo'],suffixes=('_orig',''),validate='m:1')
        x=x[x.use]
        for tag,testa in [('comuni',x.match),('tutte',x.use),('separate',x.separate)]:
            parts=[];arr=[]
            for (m,h),g in x[testa].groupby(['market','h']):
                v,z,ms=stats(g,models)
                parts.append(v.assign(scope=scope,sample=tag,market=m,h=h));arr.append(z)
                if tag=='comuni':
                    for year,sub in g.groupby(g.mo.str[:4]):
                        t,_,_=stats(sub,['exp7_netta','exp7_pura','exp7_D_netta','exp7_D_pura'])
                        ann.append(t.assign(market=m,h=h,scope=scope,year=year))
                    rows=g[K+['position','mo','h','ret','slot','trend','cont','slow','decel']+models].assign(scope=scope)
                    test.append(rows)
            t=pd.concat(parts,ignore_index=True);tt.append(t)
            if tag=='comuni':
                s=np.concatenate(arr,axis=1)
                for b in [6,3,12]:bb.append(ci(t,boot(t,s,b),b,'F'))
    save(pd.concat(tt),'tassi_F.csv');save(pd.concat(bb),'bande_F.csv');save(pd.concat(ann),'anni_F.csv');save(pd.concat(test),'casi_F.csv.gz')
    print(pd.concat(bb).query("scope=='Piano' and block==6 and h in ['M','21']").pivot(index='model',columns=['h','market'],values='delta').round(3))
if __name__=='__main__':main()
