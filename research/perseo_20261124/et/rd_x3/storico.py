from modello import *
from dati import flagship,panel
from diretto import clean
from storia import partial
from valuta import boot,save
assert (P/'storico.ok').exists()
def panel4(m):
    a=clean(m)
    if m=='TR':return a
    with np.load(panel/f'{m}.npz') as ar:
        idx=pd.DatetimeIndex(ar['dates']);n=idx.searchsorted('2026-11-02',side='right')
        idx=idx[:n];assert idx.is_unique and idx.is_monotonic_increasing and idx[-1]==a['days'][-1]
        np.testing.assert_array_equal(idx[-len(a['days']):],a['days'])
        o,h,l,c,v=[ar[k][:n].astype(float) for k in ['open','high','low','close','volume']]
    valid=(o>0)&(c>0)&(h>=l)&(l>0)&np.isfinite(o+c+h+l)
    bad=valid&((o>h*1.00001)|(o<l*.99999)|(c>h*1.00001)|(c<l*.99999))
    ok=valid&~bad
    a.update(days=idx,o=np.where(ok,o,np.nan),c=np.where(ok,c,np.nan),v=np.where(ok&np.isfinite(v)&(v>0),v,0.),
        bad=bad,div=np.zeros_like(c),mo=np.flatnonzero(~idx.to_period('M').duplicated()))
    return a
def run(m):
    d=panel4(m);idx=d['days'];mo=d['mo'];ul=d['ul']
    c=d['c'];cash=d['div'].cumsum(0);o=d['o'];v=d['v']
    adv=pd.DataFrame(np.where(v>0,v*c,0.)).rolling(21).mean().to_numpy()
    r=ratio(c+d['div'],sposta(c,1))
    j0=ul.symbol.tolist().index('SPY' if m=='USA' else 'EXSA.DE')
    end=mo[mo>=777];assert end.min()>=777
    periods=np.arange(-125,1)[None,:]+end[:,None]
    rr=r[periods];bb=r[periods,j0][:,:,None]
    ok=np.isfinite(rr)&np.isfinite(bb);n=ok.sum(1)
    aa=np.where(ok,rr,0.);b=np.where(ok,bb,0.)
    a0=np.where(ok,aa-(aa.sum(1)/n.clip(1))[:,None,:],0.)
    b0=np.where(ok,b-(b.sum(1)/n.clip(1))[:,None,:],0.)
    vol=np.sqrt(np.sum(a0*a0,1)/np.maximum(1,n-1));den=np.sum(b0*b0,1)
    beta=np.divide(np.sum(a0*b0,1),den,out=np.full_like(den,np.nan),where=(den>0)&(n>=100))
    def ret(p,q):
        return ratio(c[end-q]+cash[end-q]-cash[end-p],c[end-p])
    fs=dict(annuo=ret(252,21),breve=ret(21,0),lungo=ret(777,21),vol=vol,beta=beta)
    t=np.arange(end[0],len(idx));i=end.searchsorted(t,side='right')-1
    assert (end[i]<=t).all()
    date=idx[t];after=pd.to_datetime(ul.listing,errors='coerce').to_numpy()
    listed=np.isnat(after)[None,:]|(idx[end[i]-777].to_numpy()[:,None]>=after)
    valid=listed&(adv[t]>=1e6)&np.isfinite(c[t])&np.isfinite(np.stack(list(fs.values()))).all(0)[i]
    mask=flagship(adv[t],valid,pd.factorize(ul.gruppo17)[0])
    use=np.where(mask.any(0))[0]
    st={k:v[i][:,use] for k,v in fs.items()};mask=mask[:,use]
    z=st['lungo'];rk=rank(z,mask);num=mask.sum(1)[:,None];k=num//5
    cuts={'alto':rk>num-k,'basso':rk<=k,'centro':(rk>k)&(rk<=num-k)}
    out={};pred={}
    for h in (5,21):
        a=t+1;b=a+h;safe=b<len(idx)
        aa=a.clip(max=len(idx)-1);bb=b.clip(max=len(idx)-1)
        y=ratio(o[bb][:,use]+cash[bb][:,use]-cash[aa][:,use],o[aa][:,use]);y[~safe]=np.nan
        pred['y'+str(h)]=y
        for period,w in [('fino2019',(idx[bb].year<=2019)),('2020_22',(date.year>=2020)&(idx[bb].year<=2022)),('dal2023',date>='2023-02-01')]:
            w=w&safe
            if not w.any():continue
            v=mask[w]&np.isfinite(y[w]);days=date[w];good=v.sum(1)>=10
            if not good.any():continue
            val=y[w];ic=corr(z[w],val,v)
            row={'IC36':ic,'delta12':ic-corr(st['annuo'][w],val,v),'delta21g':ic-corr(st['breve'][w],val,v),
                 'parziale':partial(z[w],val,[st['vol'][w],st['beta'][w]],v)}
            avail=good&np.logical_and.reduce([(q[w]&v).any(1) for q in cuts.values()])
            mm={name:np.where(avail,np.nanmean(np.where(q[w],val,np.nan),1),np.nan)*1.e4 for name,q in cuts.items()}
            for name in ['alto','basso']:row[name+'_pb']=mm[name]-mm['centro']
            vv=mask[w]&(mask[w].sum(1)>=10)[:,None]
            info.append(dict(area=m,periodo=period,H=h,da=days[good][0].date(),a=days[good][-1].date(),date=len(days),
                             valide=good.sum(),etf_mediani=np.median(v.sum(1)[good]),righe=vv.sum(),assenti=(vv&~v).sum(),
                             incoerenti_t=d['bad'][t[w]].sum()))
            for off in range(h):
                a0=ic[off::h];phase.append(dict(area=m,periodo=period,H=h,fase=off,n=np.isfinite(a0).sum(),ic=np.nanmean(a0)))
            df=pd.DataFrame(row,index=days)
            for year,s in df.groupby(days.year):
                annual.append(dict(area=m,periodo=period,H=h,anno=year,n=s.IC36.count(),**s.mean().to_dict()))
            for metric in row:out.setdefault(period,{})[(h,metric)]=df[metric]
    ii,jj=np.where(mask)
    pd.DataFrame(dict(data=date[ii],t=t[ii],j=use[jj],stima=end[i[ii]],adv=adv[t[ii],use[jj]],**{k:x[ii,jj] for k,x in {**st,**pred}.items()})).to_parquet(Q/f'{m}_storico.parquet',index=False,compression='zstd')
    for period,obj in out.items():
        tab=pd.DataFrame(obj)
        tab.to_csv(Q/f'giorni_{m}_storico_{period}.csv')
        mu,se,lo,hi=boot(tab.to_numpy())
        for i,k in enumerate(obj):
            bands.append(dict(area=m,periodo=period,H=k[0],misura=k[1],n=tab[k].count(),media=mu[i],se=se[i],t=mu[i]/se[i],inf=lo[i],sup=hi[i]))
    print(m,'ok',flush=True)
annual=[];info=[];phase=[];bands=[]
for m in ('TR','EU','USA'):run(m)
save(annual,'storico_anni');save(info,'storico_copertura');save(bands,'storico');save(phase,'storico_fasi')
s=pd.DataFrame(bands)
checks=[]
for h in (5,21):
    r=s[(s.H==h)&s.misura.isin(['IC36','parziale','delta12','delta21g'])]
    checks.append(dict(H=h,confronti=len(r),positivi=(r.inf>0).sum(),passa=len(r)==28 and (r.inf>0).all()))
save(checks,'storico_esito')
