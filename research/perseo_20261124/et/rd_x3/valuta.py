from modello import *
from dati import market,aree
import warnings
assert __debug__
warnings.filterwarnings('ignore',message='Mean of empty slice')
def boot(a,seed=31122026,block=42):
    n=len(a)
    k=max(1,int(np.ceil(n/block)))
    rng=np.random.default_rng(seed)
    v=np.isfinite(a).astype(float);z=np.nan_to_num(a)
    mu=np.nanmean(a,axis=0);runs=[]
    for lo in range(0,4999,256):
        length=min(256,4999-lo)
        i=(rng.integers(0,n,(length,k,1))+np.arange(block))%n
        t=i.reshape(length,k*block)[:,:n]
        freq=np.bincount((t+n*np.arange(length)[:,None]).ravel(),minlength=n*length).reshape(length,n).astype(float)
        runs.append((freq@z)/(freq@v))
    samples=np.vstack(runs);se=samples.std(0,ddof=1)
    assert np.isfinite(samples).all()
    q=np.quantile(np.max(np.abs(samples-mu)/np.maximum(se,1e-14),axis=1),.95)
    return mu,se,mu-q*se,mu+q*se
def save(table,label):pd.DataFrame(table).to_csv(P/(label+'.csv'),index=False,float_format='%.11g')
def score(a,y,group):
    v=np.isfinite(a)&np.isfinite(y)
    vs=v.sum(1)
    return np.where(vs>=10,np.nanmean(np.where(v,abs(a-y)*1e4,np.nan),axis=1),np.nan)
def array_from(frame,key,where):
    t=frame.loc[where,['t','j',key]]
    a=t.pivot(index='t',columns='j',values=key).reindex(index=np.arange(frame.t.max()+1)).to_numpy()
    return a
def signals(m):
    a=pd.read_parquet(Q/f'{m}_stime.parquet')
    b=pd.read_parquet(Q/f'{m}_esiti.parquet')
    d=pd.concat([a,b.drop(columns=['t','j'])],axis=1)
    assert np.array_equal(a[['t','j']].values,b[['t','j']].values)
    return d
def analyse(m,d,scope,filter0):
    nm=['B','M','F','L','mom','gap','y5','y21']
    sel=d.loc[filter0,['t','j',*nm]]
    t=sel.t.to_numpy(dtype=int);j=pd.factorize(sel.j)[0]
    starts=t.min();t=t-starts
    def grid(k):
        a=np.full((t.max()+1,j.max()+1),np.nan);a[t,j]=sel[k];return a
    arrays={k:grid(k) for k in nm}
    cand=['B','M','F','L','mom']
    dates=pd.DatetimeIndex(np.load(Q/f'{m}_previsioni.npz')['days'])[starts:starts+len(arrays['B'])]
    a=arrays['F']
    val=np.isfinite(a)&np.isfinite(arrays['mom'])
    series={}
    for target in ['gap','y5','y21']:
        y=arrays[target]
        valid=val&np.isfinite(y)
        series['n_'+target]=valid.sum(1)
        for k in cand:series[target+'_'+k]=corr(arrays[k],y,valid)
    ma=arrays['gap']
    for k in ['B','M','F','L','zero']:
        guess=arrays[k] if k!='zero' else a*0
        series['mae_'+k]=score(np.where(val,guess,np.nan),ma,None)
    days=pd.DataFrame(series,index=dates)
    days.index.name='giorno'
    days.to_csv(Q/f'giorni_{m}_{scope}.csv',float_format='%.10g')
    for periodo,mask in {'totale':dates.year>0,'prima24':dates.year<2024,'dal24':dates.year>=2024,
         'pre_orari':dates<'2025-12-01','post_orari':dates>='2025-12-01',**{str(i):dates.year==i for i in np.unique(dates.year)}}.items():
        sub=days.loc[mask]
        if len(sub)<5:continue
        for k in [*cand,'zero']:
            for target in ['gap','y5','y21']:
                if k=='zero' and target!='gap':continue
                ics=sub[target+'_'+k].dropna() if k!='zero' else pd.Series(dtype=float)
                if k!='zero' and len(ics)==0:continue
                mae=sub['mae_'+k].mean() if target=='gap' and k!='mom' else np.nan
                mae_base=sub.mae_B.mean()
                measures.append(dict(area=m,insieme=scope,periodo=periodo,obiettivo=target,modello=k,
                   date=len(ics) if k!='zero' else sub.mae_zero.count(),ic=ics.mean(),icir=ics.mean()/ics.std(),
                   hit=(ics>0).mean(),mae_pb=mae,calo_mae_pct=100*(1-mae/mae_base)))
    if scope!='primario':return
    for target,H in [('y5',5),('y21',21)]:
        for i in range(H):
            sub=days.iloc[i::H]
            offsets.append(dict(area=m,orizzonte=H,fase=i,n=sub[target+'_F'].count(),
                F=sub[target+'_F'].mean(),B=sub[target+'_B'].mean(),mom21=sub[target+'_mom'].mean()))
    for gruppo,signals0 in [('apertura',{'mae_B_F':days.mae_B-days.mae_F,'ic_F_B':days.gap_F-days.gap_B}),
       ('componenti',{'mae_B_M':days.mae_B-days.mae_M,'mae_M_F':days.mae_M-days.mae_F,
                       'mae_L_F':days.mae_L-days.mae_F,'ic_F_M':days.gap_F-days.gap_M,'ic_M_B':days.gap_M-days.gap_B}),
       ('tradabile',{target+key:days[target+'_F']-(days[target+'_'+v] if v else 0)
                   for target in ('y5','y21') for key,v in [('_F',''),('_F_B','B'),('_F_mom','mom')]})]:
        d2=pd.DataFrame(signals0);mu,se,inf,sup=boot(d2.to_numpy())
        for i,k in enumerate(d2.columns):
            bands.append(dict(area=m,gruppo=gruppo,metrica=k,n=d2[k].count(),media=mu[i],se=se[i],t=mu[i]/se[i],
                inf=inf[i],sup=sup[i]))
def ordini(m):
    req=pd.read_csv('fonte/privati/richieste_sintetiche.csv')
    req=req[(req.area==m)&(req.regola=='Z')&(req.tipo=='acquisto')&(req.inviate>0)].copy()
    with np.load(f'sim8/{m}_mercato.npz') as e:
        k=req.k.to_numpy(int);j=req.j.to_numpy(int)
        req['osservato']=e['ok'][k,j]
        req['gap']=np.where(req.osservato,e['op'][k,j]/e['pc'][k,j]-1,np.nan)
        assert np.allclose(req.pc,e['pc'][k,j])
    with np.load(Q/f'{m}_previsioni.npz') as pred:
        for key in ['B','M','F','L']:req[key]=pred[key][k-1,j]
    for sc,g in req.groupby('scenario'):
        known=g[np.isfinite(g.F)&np.isfinite(g.gap)]
        for key in ['B','M','F','L','zero']:
            q=known[key] if key!='zero' else known.F*0.
            orders.append(dict(area=m,scenario=sc,metodo=key,richieste=len(g),note=len(known),date=known.k.nunique(),
              mancanti=int((~g.osservato).sum()),mae_pb=1e4*abs(known.gap-q).mean(),
              errore_per_data=1e4*abs(known.gap-q).groupby(known.k).mean().mean(),
              sopra_limite=int((known.gap>.02).sum()),oltre_stima=int((known.gap>.02+q.clip(0,.02)).sum()),
              segno=(q*known.gap>0).mean() if key!='zero' else np.nan))
    req.to_csv(Q/f'{m}_verifica_ordini.csv',index=False)
if __name__=='__main__':
    measures=[];bands=[];offsets=[];orders=[]
    for m in aree:
        a=signals(m)
        analyse(m,a,'primario',a.ammesso)
        analyse(m,a,'senza_dedup',a.valido)
        if m=='TR':analyse(m,a,'senza_EU',a.ammesso&~a.comune)
        ordini(m);print(m,'ok',flush=True)
    save(measures,'stime');save(bands,'bande');save(offsets,'fasi');save(orders,'ordini')
    b=pd.DataFrame(bands);s=pd.DataFrame(measures);o=pd.DataFrame(orders)
    tr=b[(b.area=='TR')&(b.gruppo=='apertura')];order=o[(o.area=='TR')&(o.scenario=='c1')].set_index('metodo')
    subset=s[(s.obiettivo=='gap')&(s.modello=='F')&(s.periodo=='totale')&(s.insieme=='primario')].set_index('area')
    gate={'mae_TR':subset.loc['TR','calo_mae_pct']>=5,'mae_EU':subset.loc['EU','calo_mae_pct']>0,
          'bande_TR':len(tr)==2 and tr.inf.min()>0,'ordini_c1':order.loc['F','mae_pb']<order.loc['B','mae_pb']}
    for h in (5,21):
        i=b[(b.gruppo=='tradabile')&b.metrica.str.startswith('y'+str(h)+'_')&b.area.isin(['TR','EU'])]
        gate['alpha'+str(h)]=len(i)==6 and i.inf.min()>0 and i[i.metrica=='y'+str(h)+'_F'].t.min()>2
    save([gate],'criteri');print(gate,flush=True)
    if all([gate[k] for k in ['mae_TR','mae_EU','bande_TR','ordini_c1']]):(P/'via.ok').write_text('solo esecuzione\n')
