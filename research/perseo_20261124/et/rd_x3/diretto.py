from modello import *
from rumore_diretto import relative
from dati import market,aree,bench,make
from valuta import save,boot,score
import warnings
warnings.filterwarnings('ignore',message='Mean of empty slice')
assert (P/'rumore.ok').exists() and (P/'diretto.ok').exists()
def clean(m):
    d=market(m)
    for k in ('c','o'):d[k][d['bad']]=np.nan
    return d
def references(m):
    d=clean(m)
    return pd.DataFrame(bench(d,d['days']),index=d['days'])
def run(m,ref):
    d=clean(m);idx=d['days'];mo=d['mo']
    ext=ref.reindex(idx).to_numpy()
    f,x,tg,adv,eligible,_=make(d,ext)
    ex=[];out={};daily={};win=[];count=[]
    for h in (1,5,21):
        direct=h!=1
        z=tg['y'+str(h)] if direct else tg['gap']
        target=relative(z,eligible) if direct else z
        p,w=model(f,x,target,mo,True,h,direct)
        if not direct:
            # I risultati non cambiano prima della prima barra esclusa.
            with np.load(Q/f'{m}_previsioni.npz') as prev:
                cut=idx<'2026-07-01'
                for k,v in p.items():np.testing.assert_allclose(v[cut],prev[k][cut],equal_nan=True)
        for start,end,lo,hi,label,nfit in w:
            assert start-label>=21
            win.append(dict(area=m,H=h,inizio=start,termine=end,primo=lo,ultimo=hi,ultimo_esito=label,
                         stimati=nfit,max_campioni=1+(hi-lo)//h))
        for b in (60,72):
            cut=mo[b];start=mo[b-1]
            sub={k:(v[:cut] if k in ['o','c','v','div','days'] else v) for k,v in d.items()}
            fs,xs,ts,_,el,_=make(sub,ext[:cut])
            ys=relative(ts['y'+str(h)],el) if direct else ts['gap']
            a,_=model(fs,xs,ys,[start],True,h,direct)
            for k,v in p.items():np.testing.assert_allclose(v[start:cut],a[k][start:],equal_nan=True,rtol=1.e-10,atol=1.e-12)
            del sub,fs,xs,ts,el,a
        base=eligible&np.isfinite(p['F'])&np.isfinite(tg['mom'])
        t,j=np.where(base)
        pd.DataFrame(dict(data=idx[t],t=t,j=j,adv=adv[t,j],mom=tg['mom'][t,j],y=z[t,j],**{k:v[t,j] for k,v in p.items()})).to_parquet(Q/f'{m}_pulito_{h}.parquet',index=False,compression='zstd')
        for length in ([5,21] if not direct else [h]):
            y=tg['y'+str(length)]
            for tag,v in [('primario',base)]+([('senza_EU',base&~d['other'][None,:])] if m=='TR' else []):
                ic={k:corr(a,y,v) for k,a in {**p,'mom':tg['mom']}.items()}
                if tag=='primario' and direct:
                    for k,a in ic.items():daily[str(h)+'_'+k]=a
                    for a,b in [('M','B'),('F','B'),('F','M'),('F','L'),('F','mom'),('M','mom'),('F',''),('B',''),('M','')]:
                        out[str(h)+'_'+a+('_'+b if b else '')]=ic[a]-(ic[b] if b else 0.)
                for k,a in ic.items():
                    dates=np.flatnonzero(np.isfinite(a))
                    ex.append(dict(area=m,campione=tag,stima='diretto' if direct else 'salto',segnale=k,H=length,n=len(dates),
                        primo=idx[dates[0]].date(),ultimo=idx[dates[-1]].date(),ic=np.nanmean(a),hit=np.nanmean(a[dates]>0),icir=np.nanmean(a)/np.nanstd(a,ddof=1),
                        mae_gap=np.nanmean(score(np.where(v,p[k],np.nan),tg['gap'],None)) if not direct and k!='mom' else np.nan,
                        ic_gap=np.nanmean(corr(p[k],tg['gap'],v)) if not direct and k!='mom' else np.nan))
        print(m,h,'ok',flush=True)
        del p
    daily=pd.DataFrame(daily,index=idx);daily.index.name='giorno'
    daily.to_csv(Q/f'giorni_{m}_diretto.csv')
    b=pd.DataFrame(out,index=idx)
    b=b.loc[b.notna().any(axis=1).idxmax():]
    mu,se,lo,hi=boot(b.to_numpy())
    for i,k in enumerate(b.columns):
        count.append(dict(area=m,metrica=k,n=b[k].count(),ic=mu[i],se=se[i],t=mu[i]/se[i],inf=lo[i],sup=hi[i]))
    return ex,win,count
if __name__=='__main__':
    ref_eu=references('EU');ref_us=references('USA')
    est=[];windows=[];bands=[]
    for m in aree:
        a,b,c=run(m,ref_eu if m=='USA' else ref_us)
        est+=a;windows+=b;bands+=c
        save(est,'quarantena');save(windows,'finestre_pulite');save(bands,'diretto')
    tab=pd.DataFrame(bands)
    rows=[]
    for h in (5,21):
        for k in ['M','F']:
            key=str(h)+'_'+k;names=[key,key+'_B',key+'_mom']+([key+'_L'] if k=='F' else [])
            s=tab[tab.area.isin(['TR','EU'])&tab.metrica.isin(names)]
            assert len(s)==2*len(names)
            rows.append(dict(H=h,metodo=k,t_min=s.loc[s.metrica==key,'t'].min(),limite_min=s.inf.min(),
                             passa=s.inf.min()>0 and s.loc[s.metrica==key,'t'].min()>2))
    save(rows,'criteri_diretto')
    print(pd.DataFrame(rows).to_string(index=False),flush=True)
