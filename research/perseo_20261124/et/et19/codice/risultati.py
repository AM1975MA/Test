from geometria import *
BASE=MAIN+['pura','tangente','delta_pura','seno']
ALL=BASE+['grado0','grado1','P10','P42','liv10','liv42','ampiezza','livU','limite','modulo']+[p+c for p in ['B_','C_'] for c in BASE]+['C_1908','C_1909','C_P10','C_P42']
def leggi():
    d=pd.read_csv(O/'segnali.csv.gz',dtype={'h':str},float_precision='round_trip')
    for n in ['proiezione','walsh']:
        t=pd.read_csv(O/(n+'.csv.gz'),float_precision='round_trip')
        d=d.merge(t,on=K,validate='m:1')
    sel=pd.read_csv(D/'mesi.csv');d['common']=d.mo.isin(sel.month);d['separate']=d.mo.isin(sel[sel.nonoverlap].month)
    d['okall']=d.ok & np.isfinite(d[ALL]).all(axis=1)
    d['step']=np.log1p(d.ret)/d.horizon*np.sign(d.trend)
    d['cont']=d.step>0;d['slow']=d.step<abs(d.trend);d['decel']=d.slow&d['cont'];d['inv']=d.step<0
    d['up']=d.ret>0
    return d
def selez(d):
    cov=[]
    for scope,test,n in [('ORIG',d.position>0,8),('Piano',d.slot.notna(),2)]:
        x=d[test].copy()
        a=x.groupby(['market','h','mo']).agg(n=('ok','size'),obs=('ok','sum'),allobs=('okall','sum'),valid=('valid','min'),common=('common','min'),separate=('separate','min')).reset_index()
        a['use']=a.valid&(a.obs>=n)
        a['match']=a.groupby('mo').use.transform('sum').eq(12)&a.common
        a['separate']=a.match&a.separate
        cov.append(a.assign(scope=scope))
    c=pd.concat(cov,ignore_index=True);save(c,'copertura.csv')
    return c
@lru_cache(None)
def draws(n,b):
    rnd=np.random.default_rng(20261212); r=12000
    ofs=rnd.integers(n,size=(r,(n+b-1)//b))
    idx=((ofs[:,:,None]+np.arange(b))%n).reshape(r,-1)[:,:n]
    return np.bincount((idx+np.arange(r)[:,None]*n).ravel(),minlength=n*r).reshape(r,n).astype(float)
def stats(g,models,metric='cont'):
    keys=g.mo.to_numpy();ms,idx=np.unique(keys,return_inverse=True)
    s=g[models].to_numpy(); y=g[metric].to_numpy(dtype=float)[:,None]
    plus=(s>0);minus=(s<0);n=plus+minus
    Z=np.eye(len(ms))[idx].T
    denom=Z@n.astype(float)
    def rate(x):return (Z@x)/np.maximum(denom,1)
    sums=np.stack([rate(plus*y),rate(plus),rate(minus*y),rate(minus)],axis=2)
    a=sums.sum(0)
    with np.errstate(divide='ignore',invalid='ignore'):
        pos=a[:,0]/a[:,1];neg=a[:,2]/a[:,3]
    b=rate(plus*g['cont'].to_numpy()[:,None]+minus*g.inv.to_numpy()[:,None]).mean(0)
    stats=pd.DataFrame(dict(model=models,metric=metric,months=len(ms),obs=n.sum(0),plus=plus.sum(0),minus=minus.sum(0),mplus=(sums[:,:,1]>0).sum(0),mminus=(sums[:,:,3]>0).sum(0),
       pplus=pos,pminus=neg,delta=pos-neg,strict_hit=b,trend_hit=rate(n*g['cont'].to_numpy()[:,None]).mean(0),rise_hit=rate(n*g.up.to_numpy()[:,None]).mean(0),flat_rate=rate(n*(g.ret.to_numpy()[:,None]==0)).mean(0)))
    return stats,sums,ms
def boot(t,sums,block):
    n=len(sums);k=sums.shape[1];r=draws(n,block)
    out=(r@sums.reshape(n,-1)).reshape(len(r),k,4)
    with np.errstate(invalid='ignore',divide='ignore'):
        z=out[:,:,0]/out[:,:,1]-out[:,:,2]/out[:,:,3]
    return z
def ci(t,z,block,tag):
    est=t.delta.to_numpy();s=z.std(0,ddof=1)
    ok=(s>1.e-12)&(t.months.to_numpy()>=24)&(t.mplus.to_numpy()>=12)&(t.mminus.to_numpy()>=12)&np.isfinite(z).all(0)
    q=np.quantile(np.max(abs((z[:,ok]-est[ok])/s[ok]),axis=1),.95) if ok.any() else np.nan
    w=np.where(ok,q*s,np.nan)
    return t.assign(family=tag,block=block,lo=est-w,hi=est+w,se=s,q=q,eligible=ok,comparisons=ok.sum())
def main():
    d=leggi();cov=selez(d)
    out=[];bands=[];years=[];high=[];signals=[]
    for scope,flag in [('ORIG',d.position>0),('Piano',d.slot.notna())]:
        c=cov[cov.scope==scope]
        x=d[flag&d.ok&d.valid].merge(c[['market','h','mo','match','separate','use']],on=['market','h','mo'],suffixes=('_orig',''),validate='m:1')
        x=x[x.use]
        print(scope,x[x.match].mo.nunique(),len(x[x.match]),sum(~x[x.match].okall),flush=True)
        for sample,f in [('comuni',x.match),('tutte',x.use),('separate',x.separate),('dal2023',x.match&(x.mo>='2023')),('senza_recupero',x.match&~x.archive_fallback)]:
            for met in ['cont','slow','decel','inv']:
                if sample not in ['comuni','tutte'] and met!='cont':continue
                batch=[];arr=[]
                for (m,h),g in x[f].groupby(['market','h']):
                    tab,v,ms=stats(g,ALL,met)
                    batch.append(tab.assign(market=m,h=h,scope=scope,sample=sample))
                    arr.append(v)
                    if sample=='comuni' and met=='cont':
                        signals.append(g[K+['mo','slot','position','h','ret','trend','cont','slow','decel']+ALL].assign(scope=scope))
                        for year,sub in g.groupby(g.mo.str[:4]):
                            t,_,_=stats(sub,['livello','grezza','costante','netta','B_netta','C_netta','C_pura'])
                            years.append(t.assign(market=m,h=h,scope=scope,year=year))
                        for p in ['','B_','C_']:
                            for hi,sub in g.groupby((g[p+'peso']>=.5)&(g[p+'peso0']>=.5)):
                                t,_,_=stats(sub,[p+k for k in ['livello','grezza','netta','pura']])
                                high.append(t.assign(market=m,h=h,scope=scope,high=hi))
                t=pd.concat(batch,ignore_index=True)
                out.append(t)
                if sample!='comuni':continue
                s=np.concatenate(arr,axis=1)
                for label,models in [('principale',MAIN),('B',[k for k in ALL if k.startswith('B_')]),('C',[k for k in ALL if k.startswith('C_')]),('diagnosi',[k for k in ALL if k not in MAIN and not k.startswith(('B_','C_'))])]:
                    ix=np.where(t.model.isin(models))[0];u=t.iloc[ix].reset_index(drop=True)
                    for b in ([6,3,12] if met=='cont' and label!='diagnosi' else [6]):
                        z=boot(u,s[:,ix],b)
                        bands.append(ci(u,z,b,label))
                        if label in ['principale','B','C'] and met=='cont':
                            a=np.where(u.model.str.endswith('netta'))[0];j=np.where(u.model.str.endswith('grezza'))[0]
                            df=u.iloc[a][['market','h','scope','sample','metric','months']].copy()
                            for k in ['mplus','mminus']:df[k]=np.minimum(u[k].to_numpy()[a],u[k].to_numpy()[j])
                            df['model']=label+'_netta_meno_grezza'
                            df['delta']=u.delta.to_numpy()[a]-u.delta.to_numpy()[j]
                            bands.append(ci(df,z[:,a]-z[:,j],b,'incremento_'+label))
    save(pd.concat(out,ignore_index=True),'tassi.csv')
    save(pd.concat(years,ignore_index=True),'anni.csv');save(pd.concat(high,ignore_index=True),'ampiezze.csv')
    save(pd.concat(signals,ignore_index=True),'casi.csv.gz')
    u=pd.concat(bands,ignore_index=True);save(u,'bande.csv')
    for met in ['cont','slow']:
        z=u[(u.metric==met)&(u.block==6)&(u.scope=='ORIG')]
        print(met,z[z.model.isin(MAIN+['pura','tangente','B_netta','C_livello','C_grezza','C_netta','C_pura','C_tangente','C_1908','C_1909','limite'])].pivot_table(index='model',columns=['h','market'],values='delta').round(3).to_string())
        print(z[(z.lo>0)|(z.hi<0)][['market','h','model','delta','lo','hi']].head(12))
if __name__=='__main__':main()
