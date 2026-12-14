from piani import *
F=['D','I','B','B_21','soloR','R21','V21','X21','ampR','ampV','recent']
def make(x,mode,cols):
    month,ix=np.unique(x.mo.to_numpy(),return_inverse=True)
    cats=(x.direction.to_numpy()>0).astype(int);ncat=2
    if mode>0:
        cats=4*cats+2*x.strong.to_numpy()+x.with3.to_numpy(); ncat=8
    if mode>1:
        cats=2*cats+(x.vol21>x.vmed).to_numpy();ncat*=2
    block=ix*ncat+cats
    n=len(month)
    Z=x[cols].to_numpy(dtype=float)
    results=[]
    for sig in F+['discordi']:
        s=x['B_21' if sig=='discordi' else sig].to_numpy()
        valid=np.isfinite(s)&(abs(s)>1.e-12)
        if sig=='discordi':valid&=(s*x.R21.to_numpy()<0)
        idx=block*2+(s>0).astype(int)
        def bc(v):return np.bincount(idx,weights=v,minlength=n*ncat*2).reshape(n,ncat,2)
        cnt=bc(valid);ok=cnt.min(-1)>=2;count=ok.sum(1)
        if not (count>0).any():continue
        obs=cnt*ok[...,None]
        data=dict(mo=month,signal=sig,ng=count,n=obs.sum((1,2)))
        for j,c in enumerate(cols):
            y=(bc(valid*Z[:,j])/np.maximum(cnt,1)*ok[...,None]).sum(1)/np.maximum(count[:,None],1)
            data[c]=y[:,1]-y[:,0];data[c+'_p']=y[:,1];data[c+'_n']=y[:,0]
        results.append(pd.DataFrame(data)[count>0])
    return pd.concat(results,ignore_index=True)
def variants(z,cal,m,mode,cols,h):
    res=[]
    for sig,t in z.groupby('signal'):
        n=len(t)
        for key in cols:
            v=t[key].to_numpy();s=dict(market=m,calendar=cal,h=h,match=mode,signal=sig,metric=key,nm=n,n=t.n.sum(),delta=v.mean(),qplus=t[key+'_p'].mean(),qminus=t[key+'_n'].mean(),trim=(v.sum()-v.max())/(n-1) if n>1 else np.nan,frac=(v>0).mean())
            if n>=24 and key in ['cont','volup','loss']:
                q=boot(n,6)@v/n
                s.update(zip(['lo','hi'],2*v.mean()-np.quantile(q,[.975,.025])))
            for era,f in [('pre',t.mo<'2022'),('post',t.mo>='2022')]:
                s[era]=v[f].mean() if f.any() else np.nan
            res.append(s)
    for k in ['R21','V21','soloR','B']:
        c=z[z.signal=='B_21'].set_index('mo')
        r=z[z.signal==k].set_index('mo')
        diff=(c[cols]-r[cols]).dropna()
        for key in cols:
            v=diff[key].to_numpy();n=len(v)
            if n<1:continue
            s=dict(market=m,calendar=cal,h=h,match=mode,signal='oltre_'+k,metric=key,nm=n,delta=v.mean())
            if n>=24 and key in ['cont','volup','loss']:
                q=boot(n,6)@v/n
                s.update(zip(['lo','hi'],2*v.mean()-np.quantile(q,[.975,.025])))
            res.append(s)
    return res
def main():
    out=[];stats=[];detail=[]
    for cal in ['Inizio','Mezzo']:
        for m in M:
            g=pd.read_csv(O/('scambio_'+cal+'_'+m+'.csv.gz'),float_precision='round_trip')
            g['vmed']=g.groupby('mo').vol21.transform('median')
            for h in ['M','21']:
                x=split(g,h)
                for mode in [0,1,2]:
                    if mode==2 and h!='M':continue
                    y=x.copy()
                    cols=['cont','brake','signedret']
                    if mode==2:
                        y=y[np.isfinite(y.nextvol)&np.isfinite(y.minimum)].copy()
                        y['volup']=y.nextvol>y.vol21;y['loss']=y.minimum<-.05
                        cols+=['volup','loss','minimum']
                    z=make(y,mode,cols)
                    out.extend(variants(z,cal,m,mode,cols,h))
                    if mode==0 and h=='M':
                        same=y.B_21*y.R21>0
                        stats.append(dict(market=m,cal=cal,n=len(y),agree=same.mean(),pos=(y.B_21>0).mean(),corr=y.B_21.corr(y.R21)))
                    if h=='M' and mode in [0,2]:
                        detail.append(z[z.signal.isin(['B_21','R21','X21','discordi'])].assign(calendar=cal,market=m,mode=mode))
            print(m,cal,flush=True)
    save(pd.DataFrame(out),'attribuzione.csv');save(pd.DataFrame(stats),'accordo.csv');save(pd.concat(detail,ignore_index=True),'dettaglio_E.csv.gz')
    t=pd.DataFrame(out)
    print(t.query('metric=="cont" and h=="M" and match==0').pivot_table(index='signal',columns=['calendar','market'],values='delta').round(4).to_string())
    print(t.query('metric=="volup" and h=="M" and match==2').pivot_table(index='signal',columns=['calendar','market'],values='delta').round(4).to_string())
if __name__=='__main__':main()
