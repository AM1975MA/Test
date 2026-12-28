"""Non usato dai modelli. Statistiche per mese, settore, conto e bande simultanee W26."""
from settori import *
a=pd.read_csv(P/'stime.csv.gz')
b=pd.read_csv(P/'stime_B.csv.gz')
u=pd.read_csv(P/'stime_alt.csv.gz')
key=['area','g','t','settore']
assert a[key].equals(u[key]) and a[key].equals(b[key]) and a.y.notna().all()
np.testing.assert_allclose(a.y,u.y,rtol=0,atol=1.e-12)
assert len(a)==29168
a['insieme']=np.where(a.g=='FULL','intero','panieri')
a['alt']=u.err_base-u.err_storico
for k in ['RETURN','HYBRID','FULL']:a['err_'+k]=b['err_'+k];a[k]=b[k]
models=['storico','breve','RETURN','HYBRID','FULL']
for k in models:a['gain_'+k]=a.err_base-a['err_'+k]
M0=['area','insieme'];K=M0+['mese'];J=K+['g']
cov=a.groupby(M0).agg(righe=('g','size'),tagli=('g','nunique'),mesi=('t','nunique'),linee=('linee','sum'),valide=('valide','sum'),famiglie=('famiglie','sum'),val_fam=('utili','sum'),segnali=('FULL','count'),n_min=('n','min'),n_max=('n','max')).reset_index()
write(cov,'copertura')
kset=['H','filtro','libero','D','N','R','ridge']
errors=['err_base','err_storico','err_breve','alt']+['gain_'+k for k in models]
monthly=a.groupby(J)[errors].mean()
sector=[];spread=[]
for k in kset:
 def gap(col):
  z=a.groupby(J+[k])[col].mean().unstack()
  return z[1]-z[0]
 y=gap('y');monthly['s_'+k]=y
 if k=='H':monthly['ritardo']=gap('rit')
 sel=a[a[k]==1].copy()
 sel['scarto']=sel.y-a.loc[a[k]==0].groupby(J).y.mean().reindex(pd.MultiIndex.from_frame(sel[J])).to_numpy()
 f=sel.groupby(K+['settore']).agg(scarto=('scarto','mean'),conti=('g','size'),rendimento=('y','mean'),rid_mse=('gain_storico','mean')).reset_index()
 f['vince']=f.scarto>0;f['neg']=f.rendimento<0
 w=f.groupby(M0+['settore']).agg(mesi=('mese','nunique'),casi=('conti','sum'),vinti=('vince','sum'),perdite=('neg','sum'),differenza=('scarto','mean'),mediana=('scarto','median'),ritorno=('rendimento','mean'),rid_mse=('rid_mse','mean')).reset_index()
 w['segnale']=k;sector.append(w)
 if k=='H':write(f,'settore_mese',P)
monthly=monthly.reset_index()
months=monthly.groupby(K).mean(numeric_only=True).reset_index()
write(pd.concat(sector),'settori');write(months,'mesi');write(monthly,'panieri_mese',P)
periods={'totale':(0,34),'pre26':(0,24),'2024':(0,12),'2025':(12,24),'2026':(24,34)}
t=[];econ=[];deltas=[];st=[];om=[]
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
mult=np.array([np.bincount(h,minlength=34) for h in idx])
bands={'W26':[],'W26B':[]}
def boot(k,metric,x):
 valid=np.isfinite(x);obs=np.nanmean(x)
 rep=mult@np.nan_to_num(x)/(mult@valid)
 bands['W26B' if metric in ('RETURN','HYBRID','FULL') else 'W26'].append([*k,metric,obs,rep])
for key0,r in months.groupby(M0):
 m,scope=key0;z=r.sort_values('mese')
 assert len(z)==34
 boot(key0,'settori',z.s_H.values)
 for k in ['storico','RETURN','HYBRID','FULL']:boot(key0,k,z['gain_'+k].values)
 for tag,(i,j) in periods.items():
  f=z.iloc[i:j];d=f.s_H.dropna()
  t.append([*key0,tag,len(d),sum(d>0),d.mean(),d.median(),d.min(),d.max(),f.ritardo.mean(),*[f[c].mean() for c in errors],*[f['s_'+k].mean() for k in kset[1:]]])
  if tag=='totale':
   best=f.loc[f.s_H.idxmax()]
   om.append([*key0,best.mese,best.s_H,(d.sum()-best.s_H)/(len(d)-1),f.loc[f.s_H.idxmin()].mese])
 sample=G[1:] if scope=='panieri' else G[:1]
 scores=[]
 for g in sample:
  with np.load(P/'KO'/f'{g}_{m}.npz') as ar:
   mo=ar['mo'][48:83];days=pd.DatetimeIndex(ar['dates'])[mo];st0=mo[0];mo=mo-st0
   for sc in ['base','ritardo','costi']:
    paths={}
    for name in ['D','R','DP','NP','RP']:
     lab=name+'_'+sc;nav=ar[lab];orders=ar[lab+'_ord'];paths[name]=np.diff(np.log(nav[mo]))
     for tag,(i,j) in periods.items():
      yr=(days[j]-days[i]).days/365.2425
      v=nav[mo[i]:mo[j]+1];f=orders[(orders['day']>=mo[i]+st0)&(orders['day']<mo[j]+st0)]
      ret=100*((v[-1]/v[0])**(1/yr if j-i>12 else 1)-1);dd=100*(v/np.maximum.accumulate(v)-1).min()
      econ.append([m,scope,g,sc,tag,name,ret,dd,len(f),f['fee'].sum(),v[-1]])
    if sc=='base':scores.append(np.stack([paths['DP'],paths['NP']]))
 years=(days[-1]-days[0]).days/365.2425
 scores=np.array(scores)
 obs=np.median(np.diff(-np.expm1(scores.sum(axis=2)/years),axis=1))*100
 sim=np.median(np.expm1(scores[:,0]@mult.T/years)-np.expm1(scores[:,1]@mult.T/years),axis=0)*100
 bands['W26'].append([*key0,'CAGR_DP_NP',obs,sim])
f=pd.DataFrame(t,columns=['area','insieme','periodo','mesi','vinti','spread','mediana','min','max','ritardo']+errors+['s_'+k for k in kset[1:]])
write(f,'trasferimento')
write(pd.DataFrame(om,columns='area insieme migliore scarto senza_migliore peggiore'.split()),'omissione')
e=pd.DataFrame(econ,columns='area insieme g scenario periodo modello risultato dd ordini costi saldo'.split())
write(e,'conti',P)
p=M0+['scenario','periodo']
write(e.groupby(p+['modello'])[['risultato','dd','ordini','costi','saldo']].median().reset_index(),'conti')
for k,h in e.groupby(p):
 v=h.pivot(index='g',columns='modello',values='risultato')
 w=h.pivot(index='g',columns='modello',values='dd')
 for u0,v0 in [('DP','NP'),('DP','RP'),('NP','RP'),('D','R')]:
  diff=v[u0]-v[v0];dd=w[u0]-w[v0]
  deltas.append([*k,u0,v0,len(v),v[u0].median(),v[v0].median(),diff.median(),sum(diff>1e-8),w[u0].median(),w[v0].median(),dd.median(),sum(dd< -1e-8)])
q=pd.DataFrame(deltas,columns=p+'candidato contro n resa controllo delta vinti dd dd0 differenza_dd peggiori'.split())
write(q,'confronti')
for group,entries in bands.items():
 assert len(entries)==18
 reps=np.stack([x[-1] for x in entries]);obs=np.array([x[-2] for x in entries]);ok=np.isfinite(reps).all(0)
 sd=reps[:,ok].std(axis=1,ddof=1);assert (sd>0).all() and ok.sum()>=9500
 crit=np.quantile(np.max(np.abs((reps[:,ok]-obs[:,None])/sd[:,None]),axis=0),.95)
 for r,dev in zip(entries,sd):
  val=r[-2]
  if r[2]=='CAGR_DP_NP':assert np.isclose(val,q.query('area==@r[0] and insieme==@r[1] and scenario=="base" and periodo=="totale" and candidato=="DP" and contro=="NP"').delta.item())
  st.append([group,*r[:-1],ok.sum(),dev,crit,val-dev*crit,val+dev*crit])
ci=pd.DataFrame(st,columns='test area insieme metrica stima repliche se soglia inf sup'.split());write(ci,'intervalli')
print(f.query("insieme=='panieri'").round(3).to_string(index=False))
print(ci.round(4).to_string(index=False))
print(q.query("candidato=='DP' and contro=='NP' and periodo in ['totale','pre26']").round(2).to_string(index=False))
print(pd.concat(sector).query("insieme=='panieri' and segnale=='H'").round(2).to_string(index=False))
