"""Risultati sui conti continui accanto alle prove sulle singole decisioni."""
from conti import *
def write(x,n):
    pd.DataFrame(x).to_csv('g3/'+n+'.csv',index=False,float_format='%.10g')
from functools import lru_cache
@lru_cache(None)
def periods():
    z=load('gpriv/conti.npz');i=np.arange(82)
    return dict(intero=i>=0,prima2024=i<48,dal2024=i>=48,triennio=(i>=24)&(i<60),ord22=z['ordinary'],forti=z['strong'],altri69=~z['strong'])
def times(y):
    dd=y/np.maximum.accumulate(y)-1
    t=np.arange(len(y));age=t-np.maximum.accumulate(np.where(dd>=0,t,0))
    return dd,age
def monthly(y,mo):return np.diff(np.log(y[mo]))
def perf(x):return np.expm1(np.sum(x))*100
def measures(y,o,mo,ref,dates):
    x=monthly(y,mo);r=monthly(ref,mo);p=periods();strong=p['forti']
    d=mo[24];u=mo[60];ts=(dates[-1]-dates[0])/np.timedelta64(1,'D')/365.2425
    dd,age=times(y);st=slice(d+1,u+1)
    cost=o['fee'];day=o['day'].astype(int);md=np.searchsorted(mo,day,side='right')-1
    def drop(mask):
        j=np.where(mask)[0];keep=j[np.argsort((x-r)[j])[:-3]]
        return perf(x[keep])-perf(r[keep])
    return dict(finale=y[-1],cagr=100*np.expm1(x.sum()/ts),dd=100*dd.min(),vol=100*np.std(np.diff(np.log(y)))*np.sqrt(252),
       **{k:perf(x[v]) for k,v in p.items()},sopra10=(x[strong]>=np.log(1.1)-1e-12).sum(),fattore_forti=100*np.exp((x-r)[strong].sum()),
       stallo=(age[st]>=63).sum(),stallo_tot=(age>=63).sum(),massimo_stallo=age.max(),sotto_inizio=(y[st]<y[d]).sum(),
       giorni_perdita_triennio=(dd[st]<-.10).sum(),dd_triennio=100*dd[st].min(),ordini=len(o),commissioni=cost.sum(),
       onere_pb=1e4*np.sum(cost/y[day]),ordini22=p['ord22'][md].sum(),costi22_pb=1e4*np.sum((cost/y[day])[p['ord22'][md]]),
       esposizione_scambi=100*np.sum(abs(o['qty']*o['price'])/y[day])/82,senza3_ord=drop(p['ord22']),senza3_tot=drop(p['intero']),
       mesi_migliori=(x>r+1.e-10).sum(),mesi_peggiori=(x<r-1.e-10).sum(),scarto_logmedio=1e4*(x-r).mean())
def bands(y,B=6):
    n=len(y);rng=np.random.default_rng(10863)
    starts=rng.integers(n,size=(4999,(n+B-1)//B))
    ix=((starts[:,:,None]+np.arange(B))%n).reshape(4999,-1)[:,:n]
    w=np.zeros((4999,n));np.add.at(w,(np.arange(4999)[:,None],ix),1.)
    sim=w@y/n;mu=y.mean(0);sd=sim.std(0,ddof=1).clip(min=1e-12)
    z=np.abs((sim-mu)/sd).max(1);m=np.quantile(z,.95)
    return mu,mu-sd*m,mu+sd*m,((z[:,None]>=np.abs(mu/sd)).sum(0)+1)/5000
def detail(m,g,summary,tests,yearly,notes,events):
    z=load(P/(m+'_'+g+'_state.npz'));a=load(P/(m+'_'+g+'_conto.npz'))
    with np.load('sim8/'+m+'_mercato.npz') as e:dates=e['days'];mo=e['mo']
    h=z['h'];today=np.minimum(81,np.searchsorted(mo,h,side='right')-1)
    p=periods()
    x={};checks=[]
    for sc in S:
        ref=a[sc+'Z']
        for k in names:
            token=sc+k;y=a[token];o=a[token+'o']
            v=measures(y,o,mo,ref,dates)
            checks.append(a['check_'+token])
            info=dict(area=m,gruppo=g,scenario=sc,metodo=k)
            summary.append(dict(**info,**v))
            if g!='FULL':continue
            r=monthly(y,mo)
            if k!='Z':x[token]=1.e4*(r-monthly(ref,mo))
            for year in range(2020,2027):
                b=np.flatnonzero((mo[:-1]>=mo[(year-2020)*12])&(np.arange(82)<(year-2019)*12))
                yearly.append(dict(**info,anno=year,rendimento=perf(r[b]),mesi=len(b)))
    checks=np.array(checks)
    notes.append(dict(area=m,gruppo=g,conti=len(checks),saldi=checks[:,0].sum(),movimenti=checks[:,1].sum(),
           scarto_max=checks[:,3].max(),cassa_min=checks[:,4].min(),margine_min=checks[:,5].min(),
           max_strumenti=checks[:,8].max(),occasioni=len(h),rami_maturi=np.isfinite(z['effects'][:,:,2]).sum()))
    if g=='FULL':
        for B in (3,6,12):
            mx=bands(np.column_stack(list(x.values())),B)
            for i,k in enumerate(x):
                tests.append(dict(area=m,blocco=B,scenario=k[:2],metodo=k[2:],media=mx[0][i],inf=mx[1][i],sup=mx[2][i],p=mx[3][i]))
    target=a['target'];pred=a['pred'];base=a['baseline']
    for kk in ['intero','triennio','ord22','forti']:
        mask=(p[kk][today])&np.isfinite(target[:,0])
        calibrated=mask&(a['sel']>=0)
        for k in 'AVTBMNP':
            use=mask&a['gate_'+k]
            loss=lambda j: np.mean((pred[calibrated,j]-target[calibrated,j])**2) if calibrated.any() else np.nan
            err=lambda j: np.mean((base[calibrated,j]-target[calibrated,j])**2) if calibrated.any() else np.nan
            vals=z['effects'][use,:,:3].mean(1)
            events.append(dict(area=m,gruppo=g,metodo=k,periodo=kk,n=mask.sum(),test=calibrated.sum(),pause=use.sum(),
                vincite=(target[use,0]>1e-10).sum(),perdite=(target[use,0]<-1e-10).sum(),rialzi_persi=target[use,2].sum(),
                evitati=target[use,1].sum(),g5=1e4*vals[:,0].mean() if len(vals) else np.nan,
                g10=1e4*vals[:,1].mean() if len(vals) else np.nan,g21=1e4*vals[:,2].mean() if len(vals) else np.nan,
                rientro=1e4*(vals[:,2]-vals[:,1]).mean() if len(vals) else np.nan,
                mse=loss(0),mse_media=err(0),brier_persi=loss(2),brier_persi_media=err(2),brier_evitati=loss(1),brier_evitati_media=err(1)))
def run(gs=G):
    summary=[];tests=[];yearly=[];notes=[];events=[]
    for m in ['TR','USA','EU']:
        for g in gs:detail(m,g,summary,tests,yearly,notes,events)
    a=pd.DataFrame(summary)
    z=a[a.metodo=='Z'].set_index(['area','gruppo','scenario'])
    a=a.join(z[['finale','ord22','dd','stallo','onere_pb','ordini','triennio']],on=z.index.names,rsuffix='_Z')
    for s in ['finale','ord22','dd','stallo','onere_pb','ordini','triennio']:
        a['delta_'+s]=a[s]-a[s+'_Z']
    a['congiunti']=(a.delta_finale>=0)&(a.delta_stallo<=-40)&(a.delta_ord22>=10)&(a.senza3_ord>0)&(a.fattore_forti>=95)&(a.delta_dd>=-2)
    full=a[a.gruppo=='FULL']
    write(full,'conti');write(tests,'bande');write(yearly,'anni');write(notes,'audit')
    ev=pd.DataFrame(events);write(ev[ev.gruppo=='FULL'],'decisioni')
    if len(gs)==1:return
    write(a,'tutti');write(ev,'eventi_tutti')
    agg=[]
    for (m,sc,k),v in a[a.gruppo!='FULL'].groupby(['area','scenario','metodo']):
        assert len(v)==30
        agg.append(dict(area=m,scenario=sc,metodo=k,n=len(v),sopra=(v.delta_finale>1.e-6).sum(),sotto=(v.delta_finale< -1.e-6).sum(),
          mediana_pct=100*np.median(v.delta_finale/v.finale_Z),stallo_migliora=(v.delta_stallo<0).sum(),ordinari_migliorano=(v.delta_ord22>0).sum(),
          forti_salvi=(v.fattore_forti>=95).sum(),congiunti=v.congiunti.sum(),coppie_entrambe=(v.sort_values('gruppo').delta_finale.values.reshape(-1,2)>1.e-6).all(1).sum()))
    write(agg,'meta')
    print(pd.DataFrame(notes)[['conti','saldi','movimenti','occasioni','rami_maturi']].sum())
if __name__=='__main__':run(sys.argv[1:] or G)
