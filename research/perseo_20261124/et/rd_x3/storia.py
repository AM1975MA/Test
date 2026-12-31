from diretto import clean
from modello import *
from dati import aree
from valuta import save,boot
import warnings
warnings.filterwarnings('ignore',message='Mean of empty slice')
def grid(df,k):
    return df.pivot(index='t',columns='j',values=k).to_numpy()
def centered(x,v):
    a=rank(x,v)
    return np.where(v,a-(v.sum(1)[:,None]+1)/2,0.)
def partial(a,b,controls,v):
    x=np.stack([centered(u,v) for u in controls],axis=2)
    y=np.stack([centered(u,v) for u in (a,b)],axis=2)
    xt=x.transpose(0,2,1);z=y-x@(np.linalg.pinv(xt@x)@(xt@y))
    norm=np.linalg.norm(z,axis=1)
    return np.divide((z[:,:,0]*z[:,:,1]).sum(1),norm.prod(1),out=np.full(len(v),np.nan),
              where=(v.sum(1)>=10)&(norm.min(1)>1.e-9))
def run(m):
    d=clean(m);idx=d['days'];mo=d['mo'];c=d['c'];cash=d['div'].cumsum(0)
    r=ratio(c+d['div'],sposta(c,1))
    j0=d['ul'].symbol.tolist().index('SPY' if m=='USA' else 'EXSA.DE')
    end=mo[mo>=777];assert end.min()>=777
    periods=np.arange(-125,1)[None,:]+end[:,None]
    rr=r[periods];bb=r[periods,j0][:,:,None]
    ok=np.isfinite(rr)&np.isfinite(bb);n=ok.sum(1)
    aa=np.where(ok,rr,0.);b=np.where(ok,bb,0.)
    a0=np.where(ok,aa-(aa.sum(1)/n.clip(1))[:,None,:],0.)
    b0=np.where(ok,b-(b.sum(1)/n.clip(1))[:,None,:],0.)
    vol=np.sqrt(np.sum(a0*a0,1)/np.maximum(1,n-1));den=np.sum(b0*b0,1)
    beta=np.divide(np.sum(a0*b0,axis=1),den,out=np.full_like(den,np.nan),where=(den>0)&(n>=100))
    def ret(p,q):
        return ratio(c[end-q]+cash[end-q]-cash[end-p],c[end-p])
    fs=dict(anno=ret(252,21),lungo=ret(756,0),uguale=ret(777,21),vol=vol,beta=beta)
    total={};diag=[]
    for h in (5,21):
        a=pd.read_parquet(Q/f'{m}_locale_{h}.parquet')
        a=a[a.t>=end[0]].copy()
        i=end.searchsorted(a.t.to_numpy(),side='right')-1
        assert np.all(end[i]<=a.t)
        for k,x in fs.items():a[k]=x[i,a.j.to_numpy()]
        aa=a[np.isfinite(a[list(fs)]).all(axis=1)].copy()
        g={k:grid(aa,k) for k in ('media','esito',*fs)}
        t=np.sort(aa.t.unique());dates=idx[t]
        z=g['media'];y=g['esito'];v0=np.isfinite(z);v=v0&np.isfinite(y)
        q=v.sum(1)>=10
        b={'media':corr(z,y,v)}
        for k in ['anno','lungo','uguale']:
            b[k]=corr(g[k],y,v)
            b['media_meno_'+k]=b['media']-b[k]
            b['accordo_'+k]=corr(z,g[k],v0)
        b['parziale']=partial(z,y,[g['anno'],g['uguale']],v)
        b['parziale_rischio']=partial(z,y,[g['anno'],g['uguale'],g['vol'],g['beta']],v)
        # Quinti selezionati prima della disponibilità di y. Nessun riempimento di prezzi mancanti.
        rank0=rank(z,v0);n0=v0.sum(1)[:,None];k=n0//5
        masks={'alto':rank0>n0-k,'basso':rank0<=k,'centro':(rank0>k)&(rank0<=n0-k)}
        avail=np.logical_and.reduce([(mask&v).sum(1)>0 for mask in masks.values()])&q
        avg={key:np.where(avail,np.nanmean(np.where(mask,y,np.nan),1),np.nan)*1.e4 for key,mask in masks.items()}
        for key in ['alto','basso']:b[key+'_centro_pb']=avg[key]-avg['centro']
        for key,mask in masks.items():
            present=(v0.sum(1)>=10)&(t+1+h<len(idx))
            coverage.append(dict(area=m,H=h,coda=key,da=dates.min().date(),adatte=len(a),presenti=len(aa),data_ok=avail.sum(),
                n=mask[present].sum(),mancanti=(mask[present]&~v[present]).sum()))
        dd=pd.DataFrame(b,index=dates);dd.index.name='giorno'
        dd.to_csv(Q/f'giorni_{m}_storia_{h}.csv')
        for metric in b:
            total[(h,metric)]=dd[metric]
            for year,val in dd.groupby(dates.year):
                annual.append(dict(area=m,H=h,misura=metric,anno=year,n=val[metric].count(),media=val[metric].mean()))
    table=pd.DataFrame(total)
    table=table.reindex(idx[(idx>=table.index.min())&(idx<=table.index.max())])
    for block in (42,126):
        mu,se,lo,hi=boot(table.to_numpy(),block=block)
        for i,k in enumerate(total):
            bands.append(dict(area=m,H=k[0],misura=k[1],blocco=block,n=table[k].count(),media=mu[i],se=se[i],t=mu[i]/se[i],inf=lo[i],sup=hi[i]))
    print(m,'ok',flush=True)
if __name__=="__main__":
    annual=[];coverage=[];bands=[]
    for m in aree:run(m)
    save(annual,'storia_anni');save(coverage,'storia_copertura');save(bands,'storia')
