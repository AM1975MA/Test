"""Exploratory diagnostics after ET120. No changes to the decisions."""
from freeze import *
s=unpack('forecast_').merge(unpack('outcome_'),on=ID,validate='1:1')
cat=z.source('inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz')
s=s.merge(cat[['market','ticker','origine']],on=['market','ticker'],validate='m:1')
rows=[]
for (m,d),v in s[s.complete].groupby(K):
    h=v[v.rep]
    t=v[v.up];r=t[t.rep]
    row=dict(market=m,date=d,month=d[:7],events=len(t),rep=len(r),best=v.best.sum(),positive5=t.absolute.sum(),
        extra=((~t.rep)&(t.origine=='AGGIUNTO')).sum(),without_history=(~t.hist100).sum(),
        best_strong=t.best.sum(),winners_of10=t.position.between(1,10).sum(),
        in_final=t.held.sum(),in_final_rep=r.held.sum(),in_final_top10=t[t.held].position.between(1,10).sum(),
        family_represented=t.same_family.sum(),added_ex_ranked=((t.hist100)&(~t.same_family)&t.origine.eq('AGGIUNTO')).sum())
    for k in (2,10):
        row['ceiling'+str(k)]=min(k,len(t))
        row['maxrep'+str(k)]=min(k,len(r))
        row['max10to'+str(k)]=min(k,row['winners_of10'])
        row['randomrep'+str(k)]=k*len(r)/h.valid.sum()
        row['best_orig'+str(k)]=h[h.position.le(k)].best.sum()
    rows.append(row)
b=pd.DataFrame(rows)
save(b,'capacity_months')
save(b.drop(columns=['month','date']).groupby('market').sum().reset_index(),'capacity')
d=get('predictive_months');d=d[d.universe=='all']
a=d.pivot(index='month',columns='market',values='auc_sign').dropna().sort_index()
x=a[M].values
bands=[]
for l in (6,3,12):
    n=len(x);rng=np.random.default_rng(20261212)
    j=(rng.integers(n,size=(12000,(n+l-1)//l,1))+np.arange(l))%n
    bs=x[j.reshape(12000,-1)[:,:n]].mean(1)
    sd=bs.std(0,ddof=1);mu=x.mean(0)
    q=np.quantile(np.max(abs((bs-mu)/sd),axis=1),.95)
    for i,m in enumerate(M):
        bands.append(dict(market=m,block=l,n=n,mean=mu[i],lo=mu[i]-q*sd[i],hi=mu[i]+q*sd[i]))
save(bands,'direction')
print(get('capacity').to_string(index=False))
print(get('direction').round(4).to_string(index=False))
w=get('winners')
ranks={0:'Fuori graduatoria'}
bands={'history_or_fresh':'Storia o chiusura insufficiente','other':'Famiglia assente dalla graduatoria','same_family':'Altro rappresentante della famiglia','11+':'Oltre il 10°','1-2':'1–2','3-5':'3–5','6-10':'6–10'}
it=pd.DataFrame(dict(paniere=w.market,piano=w.date,ticker=w.ticker,famiglia_locale=w.family_id,
    fascia_ORIG=w.rank_band.map(bands),posizione_ORIG=w.position.replace(0,np.nan),
    probabilita_rialzo_pct=w.p*100,posizione_modello_universo=w.rk_p.replace(0,np.nan),
    posizione_modello_rappresentanti=w.rep_p.replace(0,np.nan),coppia_U109=w.u109,
    coppia_F7=w.f7,peso_positivo=w.target,in_posizione_dopo_apertura=w.held,
    migliore_del_mese=w.best,anche_rialzo_assoluto_5pct=w.absolute))
for k in it.select_dtypes('bool'):it[k]=it[k].map({True:'Sì',False:'No'})
for k in it.columns[it.columns.str.startswith('posizione')]:it[k]=it[k].astype('Int64')
it.to_csv(O/'vincitori.csv',index=False,sep=';',decimal=',',float_format='%.4f',encoding='utf-8-sig')
assert len(it)==5811 and it.fascia_ORIG.notna().all()
