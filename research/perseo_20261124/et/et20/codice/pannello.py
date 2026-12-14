from piani import *
def matched(x,sigs,tight=False,mini=2):
    # k indica mese, poi direzione, frequenza di moto e ritorno breve.
    month,ix=np.unique(x.mo.to_numpy(),return_inverse=True)
    cats=(x.direction.to_numpy()>0).astype(int);ncat=2
    if tight:
        cats=4*cats+2*x.strong.to_numpy()+x.with3.to_numpy()
        ncat=8
    block=ix*ncat+cats
    n=len(month);Z=np.stack([x['cont'],x.brake,x.rev,x.up,x.signedret,x.r],1).astype(float)
    cols=['cont','brake','rev','up','aligned','ret']
    results=[]
    for sig in sigs:
        s=x[sig].to_numpy()
        if 'level'==sig:s=s.copy()
        flag=(s>1.e-12).astype(int)
        idx=block*2+flag
        valid=np.isfinite(s)&(abs(s)>1.e-12)
        def bincount(v):return np.bincount(idx,weights=v,minlength=n*ncat*2).reshape(n,ncat,2)
        cnt=bincount(valid)
        ok=cnt.min(-1)>=mini
        count=ok.sum(1)
        if not (count>0).any():continue
        obs=cnt*ok[...,None]
        data=dict(mo=month,signal=sig,ng=count,n=obs.sum((1,2)),nplus=obs[:,:,1].sum(1),nminus=obs[:,:,0].sum(1))
        for j,c in enumerate(cols):
            y=(bincount(valid*Z[:,j])/np.maximum(cnt,1)*ok[...,None]).sum(1)/np.maximum(count[:,None],1)
            data[c]=y[:,1]-y[:,0];data[c+'_p']=y[:,1];data[c+'_n']=y[:,0]
        results.append(pd.DataFrame(data)[count>0])
    return pd.concat(results,ignore_index=True) if results else pd.DataFrame()
def summarize(t,metric='cont',bands=False):
    x=t[metric].to_numpy()
    a=dict(metric=metric,nm=len(x),obs=int(t.n.sum()),start=t.mo.min(),end=t.mo.max(),delta=x.mean(),med=np.median(x),avgplus=t[metric+'_p'].mean(),avgminus=t[metric+'_n'].mean(),win=(x>0).mean(),trim=(x.sum()-x.max())/(len(x)-1) if len(x)>1 else np.nan,worst=x.min(),best=x.max())
    if bands and len(x)>=24:
        for b in [6,3,12]:
            delta=boot(len(x),b)@x/len(x)
            # intervalli centrati con quantili della distribuzione bootstrap dell'errore
            for name,mult in [('sim',12),('ind',1)]:
                q=.025/mult
                a[name+'lo'+str(b)],a[name+'hi'+str(b)]=2*x.mean()-np.quantile(delta,[1-q,q])
    return a
def make(raw,m):
    broad=raw[raw.src=='Archivio']
    t00=raw[raw.src=='T00']
    mn=t00.mo.min()
    pair_key=t00.mo+'|'+t00.ticker
    known=list(t00.ticker.unique())
    out=[]
    for h in ['M','21','5','10']:
        x=split(broad,h)
        sm=split(t00[t00.position>0],h)
        for tag,g,tight,mini in [
            ('base',x,False,2),('stretto',x,True,2),
            ('esterno',x[~(x.mo+'|'+x.ticker).isin(pair_key)&(x.mo>=mn)],False,2),
            ('rosa',sm,False,1),('comune',x[np.isfinite(x[PRIMARY]).all(axis=1)],False,2),
            ('mai_rosa',x[~x.ticker.isin(known)],False,2),
            ('altaV',x[x.oldweight>=.5],False,2),
            ('altaB',x[x.B_std>=.8],False,2),
            ('altaS',x[x.S_std>=.8],False,2),
            ('accordoB',x[x.B_cons==True],False,2),
            ('accordoS',x[x.S_cons==True],False,2),
            ('rialzo',x[x.direction>0],False,2),('ribasso',x[x.direction<0],False,2)]:
            if len(g)<5:continue
            u=matched(g,PRIMARY+(CHECKS if tag in ['base','stretto','rosa'] else []),tight,mini)
            if len(u):out.append(u.assign(market=m,h=h,sample=tag))
    return pd.concat(out,ignore_index=True)
def main():
    out=[];years=[];by=[]
    for m in M:
        raw=leggi(m)
        z=make(raw,m)
        save(z,'mensile_'+m+'.csv.gz')
        for (h,tag,sig),t in z.groupby(['h','sample','signal'],sort=False):
            assert t.mo.is_monotonic_increasing and t.mo.is_unique
            key=dict(market=m,h=h,sample=tag,signal=sig)
            for metric in (['cont','brake','rev','aligned'] if tag in ['base','stretto','rosa'] else ['cont']):
                out.append(dict(**key,**summarize(t,metric,h in ['M','21'] and tag in ['base','stretto','esterno','rosa'] and sig in PRIMARY)))
            if tag in ['base','stretto','rosa'] and h in ['M','21']:
                for year,g in t.groupby(t.mo.str[:4]):
                    years.append(dict(**key,year=year,**summarize(g)))
                for epoch,v in [('fino2019',t.mo<'2020'),('2020_21',t.mo.between('2020','2021-12')),('dal2022',t.mo>='2022'),('fino2021',t.mo<'2022')]:
                    if v.any():by.append(dict(**key,epoch=epoch,**summarize(t[v])))
        print(m,len(z),flush=True)
    for k,data in [('pannello',out),('anni',years),('epoche',by)]:save(pd.DataFrame(data),k+'.csv')
    t=pd.DataFrame(out)
    print(t.query("signal in @PRIMARY and sample=='base' and h=='M' and metric=='cont'")[['market','signal','nm','obs','delta','simlo6','simhi6','trim']].round(5).to_string(index=False))
    print(t.query("signal in @PRIMARY and sample in ['base','stretto','rosa','esterno','mai_rosa'] and h=='M' and metric=='cont'").pivot_table(index=['market','signal'],columns='sample',values='delta').round(4))
if __name__=='__main__':main()
