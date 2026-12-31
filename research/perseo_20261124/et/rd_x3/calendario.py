from dati import market,flagship
from modello import *
from scipy.stats import binomtest
import warnings
warnings.filterwarnings('ignore',message='All-NaN slice encountered')
def festivita():
    for y in range(2020,2027):
        def dow(m,w,i):
            s=pd.date_range(f'{y}-{m:02}-01',periods=1,freq='MS')[0]
            dates=pd.date_range(s,s+pd.offsets.MonthEnd(0))
            return dates[dates.weekday==w][i]
        yield dow(1,0,2),'MLK'
        yield dow(2,0,2),'Washington'
        yield dow(5,0,-1),'Memorial'
        for mes,giorno,id in [(6,19,'Juneteenth'),(7,4,'Independence')]:
            if mes==6 and y<2022:continue
            s=pd.Timestamp(y,mes,giorno)
            yield s+pd.Timedelta(days={5:-1,6:1}.get(s.weekday(),0)),id
        yield dow(9,0,0),'Labor'
        yield dow(11,3,3),'Thanksgiving'
assert __debug__ and (P/'rumore.ok').exists()
events=[];miss=[];allord=[]
usd=pd.DatetimeIndex(np.load('sim8/USA_mercato.npz')['days'])
req=pd.read_csv('fonte/privati/richieste_sintetiche.csv')
req=req[(req.regola=='Z')&(req.inviate!=0)&(req.tipo!='stop')].copy()
req['parziale']=req.quote_non_eseguite>0
for m in ('TR','EU'):
    d=market(m);dates=d['days'];ul=d['ul'];v=d['v']
    adv=pd.DataFrame(np.where(v>0,v*d['c'],0.)).rolling(21).mean().shift().to_numpy()
    med=pd.DataFrame(v).rolling(20).median().shift().to_numpy()
    u=flagship(adv,(adv>=1e6)&(med>0),pd.factorize(ul.gruppo17)[0])
    with np.errstate(divide='ignore',invalid='ignore'):
        volume=np.where(med>0,v/med,np.nan)
    f=dates.isin([x for x,_ in festivita()])
    for date,lab in festivita():
        if date>dates[-1]:continue
        reason=None
        if date in usd:reason='presente in USA'
        elif date not in dates:reason='assente in area'
        else:
            k=dates.get_loc(date);ctl=dates.get_indexer(date+pd.to_timedelta([-14,-7,7,14],unit='D'))
            ctl=ctl[ctl>=0];ctl=ctl[~f[ctl]]
            if len(ctl)<2:reason='meno di due date vicine'
            elif u[k].sum()<10:reason='storia insufficiente'
        if reason:
            miss.append((m,date.date(),lab,reason));continue
        main=u[k]
        # Le stesse linee sono misurate nel giorno festivo e in ciascun controllo.
        for tag,w in [('primario',main),('stessa_rosa_prima',u[ctl.min()]),('con_volume',main&(v[k]>0)&(v[ctl]>0).all(0))]:
            if w.sum()<10:continue
            b=volume[k,w];a=volume[ctl][:,w]
            for label,metric in [('volume',lambda x:np.nanmedian(x,axis=-1)),('capienza',lambda x:np.nanmean(np.minimum(x,1),axis=-1))]:
                test=metric(b);base=np.mean(metric(a))
                events.append(dict(area=m,insieme=tag,evento=lab,data=date.date(),misura=label,n=w.sum(),n_controlli=len(ctl),osservato=test,confronto=base,differenza=test-base,
                                   giorni_zero=(v[k,w]<=0).sum()))
    for sc in ('c1','c2','s1','s2'):
        t=req[(req.area==m)&(req.scenario==sc)]
        for label,mask in [('festivo',f[t.k]),('altro',~f[t.k])]:
            sub=t.loc[mask]
            allord.append(dict(area=m,scenario=sc,periodo=label,ordini=len(sub),giorni=sub.k.nunique(),ridotti_o_assenti=int(sub.parziale.sum())))
    del d,v,med,volume
df=pd.DataFrame(events);stats=[]
for key,sub in df.groupby(['area','insieme','misura']):
    rr=sub.differenza.to_numpy();n=len(rr)
    rng=np.random.default_rng(31122026)
    lo,hi=np.quantile(rr[rng.integers(0,n,(9999,n))].mean(1),[.025,.975])
    stats.append(dict(zip(['area','insieme','misura'],key))|dict(date=n,evento=sub.osservato.mean(),base=sub.confronto.mean(),
        delta=rr.mean(),inf=lo,sup=hi,ridotti=(rr<0).sum(),p_segno=binomtest(int((rr<0).sum()),int((rr!=0).sum())).pvalue))
df.to_csv(P/'giorni_festivi.csv',index=False)
pd.DataFrame(miss,columns=['area','data','evento','motivo']).to_csv(P/'esclusioni.csv',index=False)
pd.DataFrame(allord).to_csv(P/'ordini_festivi.csv',index=False)
pd.DataFrame(stats).to_csv(P/'festivita.csv',index=False)
print(pd.DataFrame(stats).query('insieme=="primario"').to_string(index=False))
