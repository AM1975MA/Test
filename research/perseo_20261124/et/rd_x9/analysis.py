from base import *
def pct(x):
    return 100*np.expm1(x.sum()) if x.size else np.nan
def draw(a):
    return 100*(a/np.maximum.accumulate(a)-1).min()
def compute(m,extra=False):
    u=market(m);m0=u.months;mo=u.mo
    choices=['Z','R2']+methods if not extra else ['Z','D','L']
    tag='alt_' if extra else ''
    with np.load(f'p09/{m}_conti.npz') as bb:
        base=bb['2020_c1_Z']/u.fx
    peaks=np.diff(np.log(base[mo]))>=np.log(1.10)
    r=[];months=[];paths=[];stats=[];picks=[];bands=[];labs=[]
    for h in [5,21]:
        for sc in tc.S:
            diffs={k:[] for k in choices if k!='Z'}
            mm={k:[] for k in choices}
            for ph in range(h):
                key=dict(area=m,H=h,scenario=sc,fase=ph)
                with np.load(P/f'{tag}{m}_{h}_{sc}_{ph:02d}.npz') as f:
                    for k in choices:
                        y=f[k+'_v'];o=f[k+'_o'];a=f[k+'_on'];s=f[k+'_act']
                        log=np.diff(np.log(y[mo]));mm[k].append(100*np.expm1(log))
                        if k=='Z':z=y;lz=log
                        elif sc=='c1' and k!='R2':diffs[k].append(1e4*np.diff(np.log(y/z)))
                        paths.append(dict(**key,metodo=k,**dict(zip(u.d[mo].strftime('%Y-%m'),y[mo]))))
                        for pr,(lo,hi) in periods.items():
                            ix=(m0>=lo)&(m0<hi);strong=peaks&ix;normal=ix&~peaks
                            left,right=np.flatnonzero(ix)[[0,-1]];x,b=mo[left],mo[right+1]
                            dd=draw(y[x:b+1]);ddz=draw(z[x:b+1])
                            delta=log-lz;gap=pct(log[ix])-pct(lz[ix])
                            ordinary=pct(log[normal])-pct(lz[normal]);n_peaks=strong.sum()
                            diff=delta[strong];lost=(diff< -1e-10).sum()
                            days=a[x:b].sum();n=s[x:b].sum()
                            hands=(o['day']>=x)&(o['day']<b)
                            if k=='Z':assert not days
                            win=gap>1e-8 and ordinary>1.e-8 and n_peaks>0 and not lost and n>0
                            r.append(dict(**key,metodo=k,periodo=pr,r=pct(log[ix]),ord=pct(log[normal]),forti=pct(log[strong]),n_forti=n_peaks,dd=dd,stallo=tc.eta(y[x:b+1]).max(),cambi=n,giorni=days,ordini=hands.sum(),
                                costi=(o['fee'][hands]/u.fx[o['day'][hands]]).sum(),vs_Z=gap,ord_vs_Z=ordinary,forti_vs_Z=pct(log[strong])-pct(lz[strong]),
                                dd_vs_Z=dd-ddz,forti_persi=lost,sotto10=(log[strong]<np.log(1.10)-1.e-10).sum(),
                                picco_peggiore=np.min(100*(np.exp(log[strong])-np.exp(lz[strong]))) if n_peaks else np.nan,
                                attivo=int(n>0),meglio=int(gap>1e-8),ord_meglio=int(ordinary>1e-8),picchi_salvi=int(not lost and n_peaks>0),economico=int(win),stretto=int(win and dd>=ddz-1e-8)))
            for k,vals in mm.items():
                ar=np.stack(vals);z0=np.stack(mm['Z'])[0]
                for i,month in enumerate(m0):
                    months.append(dict(area=m,H=h,scenario=sc,metodo=k,mese=month,forte=int(peaks[i]),Z=z0[i],mediana=np.median(ar[:,i]),minimo=ar[:,i].min(),massimo=ar[:,i].max(),peggiori=(ar[:,i]<z0[i]-1e-8).sum(),migliori=(ar[:,i]>z0[i]+1e-8).sum()))
            if sc=='c1':
                for k,values in diffs.items():
                    if not values:continue
                    ar=np.mean(values,axis=0)
                    for pr in ['2022-24','2022-26']:
                        lo,hi=periods[pr];left,right=np.flatnonzero((m0>=lo)&(m0<hi))[[0,-1]]
                        g=np.full_like(ar,np.nan);g[mo[left]:mo[right+1]]=ar[mo[left]:mo[right+1]]
                        bands.append(g);labs.append(dict(area=m,H=h,metodo=k,periodo=pr))
    for block in (42,126):
        for lab,est,lo,hi,p,n in zip(labs,*tc.bands(np.stack(bands,axis=1),block)):
            stats.append(dict(**lab,blocco=block,media_pb_log=est,inf=lo,sup=hi,p_max=p,rep=n))
    for key,v in [('fasi',r),('percorsi',paths)]:pd.DataFrame(v).to_parquet(P/f'{tag}{key}_{m}.parquet',index=False)
    save(months,tag+'mesi_'+m)
    save(stats,tag+'bande_'+m)
def summarize(extra=False):
    tag='alt_' if extra else ''
    p=pd.concat([pd.read_parquet(P/f'{tag}fasi_{m}.parquet') for m in areas],ignore_index=True)
    by=['area','H','scenario','metodo','periodo']
    values='r ord forti n_forti dd stallo cambi giorni ordini costi vs_Z ord_vs_Z forti_vs_Z dd_vs_Z forti_persi sotto10 picco_peggiore'.split()
    counts='attivo meglio ord_meglio picchi_salvi economico stretto'.split()
    g=p.groupby(by,sort=False)
    a=pd.concat([g[values].median(),g[counts].sum(),g.r.agg(['min','max','size'])],axis=1).reset_index()
    assert (a['size']==a.H).all()
    save(a,tag+'mediane')
    save(a.query('periodo=="2022-24" and scenario=="c1"'),tag+'triennio')
    save(pd.concat([pd.read_csv(O/f'{tag}mesi_{m}.csv') for m in areas]).query('forte==1'),tag+'picchi')
    save(pd.concat([pd.read_csv(O/f'{tag}bande_{m}.csv') for m in areas]),tag+'bande')
    save(p[p.fase==0],tag+'fase0')
    print(a.query('periodo=="2022-24" and scenario=="c1" and metodo in ["Z","X","D","L"]').loc[:,['area','H','metodo','r','ord','forti','dd','stallo','cambi','attivo','meglio','picchi_salvi','economico','stretto']].round(2).to_string(index=False))
if __name__=='__main__':
    alt='alt' in sys.argv
    if sys.argv[1] in areas:compute(sys.argv[1],alt)
    else:summarize(alt)
