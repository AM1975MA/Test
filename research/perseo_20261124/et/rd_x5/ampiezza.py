from base import *
from logit import models
assert (P/'prob.ok').exists() and (P/'replica_prob.ok').exists()
impact=[];bands=[];stability=[];orders=[];gate=[]
def run(m):
    buys=pd.read_parquet(Q/f'{m}_quantita.parquet').query("tipo=='acquisto'").sort_values(['data','j'])
    sample={};idx=pd.read_parquet(Q/f'{m}_fattori.parquet').index
    for h in (5,21):
        a=pd.read_parquet(Q/f'{m}_prob_{h}.parquet')
        d=pd.read_parquet(Q/f'{m}_code_{h}.parquet')
        assert np.array_equal(a[['data','j']],d[['data','j']])
        dates=idx[a.t.min():a.t.max()+1];t=a.t.to_numpy()-a.t.min();j=pd.factorize(a.j)[0]
        a['evento']=a.ultimo+a.primo
        y=grid(d,'esito',t,j)
        ymid=pd.DataFrame(y).median(1).to_numpy()
        delta=(y-ymid[:,None])*1.e4
        real=grid(a,'evento',t,j);score={}
        for k in models:
            a[k]=np.clip(a['ultimo_'+k]+a['primo_'+k],0,1)
            p=grid(a,k,t,j)
            score[k]=mean((p-real)**2,np.isfinite(real))
        low,_,high=code(p,np.isfinite(p))
        ok=np.isfinite(real)&np.isfinite(p)
        good=(low&ok).any(1)&(high&ok).any(1)
        vals={}
        for tag,w in [('alto',high),('basso',low)]:
            v=w&ok&good[:,None]
            fields={'probabilita':p,'evento':real,'assoluto_pb':abs(delta),'negativo_pb':np.maximum(-delta,0.),'positivo_pb':np.maximum(delta,0.)}
            z={k:mean(x,v) for k,x in fields.items()}
            impact.append(dict(area=m,H=h,gruppo=tag,n=good.sum(),righe=v.sum(),**{k:np.nanmean(x) for k,x in z.items()}))
            vals[tag]=z
        for key in ('evento','assoluto_pb','negativo_pb'):
            sample[(h,key)]=pd.Series(vals['alto'][key]-vals['basso'][key],index=dates)
        for k,prev in [('anno','rischio'),('completo','anno')]:
            diff=score[prev]-score[k]
            sample[(h,k)]=pd.Series(diff,index=dates)
            valid=np.isfinite(diff)
            for year in np.unique(dates[valid].year):
                mask=valid&(dates.year!=year)
                stability.append(dict(area=m,H=h,metrica=k,prova='anno_escluso',indice=year,n=mask.sum(),media=diff[mask].mean()))
            for i in range(h):
                mask=valid&((np.arange(len(valid))%h)==i)
                stability.append(dict(area=m,H=h,metrica=k,prova='fase',indice=i,n=mask.sum(),media=diff[mask].mean()))
        merged=buys.merge(a[['data','j','evento',*models]].rename(columns={'data':'vigilia'}),on=['vigilia','j'],how='left',validate='m:1')
        merged['mese']=merged.data.dt.to_period('M')
        for sc,g in merged.groupby('scenario'):
            for tag,x in [('tutte',g),('prima_del_mese',g.drop_duplicates(['j','mese']))]:
                b=x.dropna(subset=['evento','completo'])
                for model in models:
                    orders.append(dict(area=m,H=h,scenario=sc,metodo=model,campione=tag,richieste=len(x),valide=len(b),
                             giorni=b.data.nunique(),strumenti=b.j.nunique(),osservata=b.evento.mean(),prevista=b[model].mean(),
                             brier=((b.evento-b[model])**2).mean()))
    table=pd.DataFrame(sample)
    table=table.loc[table.notna().any(axis=1).idxmax():]
    table.to_csv(Q/f'giorni_{m}_ampiezza.csv')
    for block in (42,126):
        mu,se,l,u=boot(table.to_numpy(),block=block)
        for i,k in enumerate(sample):
            bands.append(dict(area=m,H=k[0],metrica=k[1],blocco=block,n=table[k].count(),guadagno=mu[i],inf=l[i],sup=u[i]))
for m in ('TR','EU','USA'):
    run(m)
    print(m,'ok',flush=True)
for h in [5,21]:
    for k in ['anno','completo']:
        a=pd.DataFrame(bands);b=pd.DataFrame(stability)
        x=a[(a.H==h)&(a.metrica==k)];y=b[(b.H==h)&(b.metrica==k)]
        gate.append(dict(H=h,incremento=k,bande_positive=(x.inf>0).sum(),bande=len(x),
             anni_min=y[y.prova=='anno_escluso'].media.min(),fasi_min=y[y.prova=='fase'].media.min(),
             supera=(x.inf>0).all() and (y[y.prova=='anno_escluso'].media>0).all()))
for o,key in [(impact,'ampiezza'),(bands,'bande_ampiezza'),(stability,'stabilita_incrementi'),(orders,'trasferimento'),(gate,'criteri_ampiezza')]:save(o,key)
