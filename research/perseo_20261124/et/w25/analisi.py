"""Statistiche W25. Tutte le elaborazioni sono successive agli ordini."""
import numpy as np,pandas as pd
from pathlib import Path
p=Path('W25/privato');r=Path('W25/riepiloghi');r.mkdir(exist_ok=True)
def load(n):
 d=pd.read_csv(p/(n+'.csv.gz'),keep_default_na=False,na_values=[''])
 d['insieme']=np.where(d.g=='FULL','intero','panieri')
 return d
def save(n,rows,cols=None,folder=r):
 a=pd.DataFrame(rows,columns=cols.split()) if cols else rows
 a.to_csv(folder/(n+'.csv'),index=False,float_format='%.10g')
 return a
periods={'totale':(0,34),'pre26':(0,24),'2024':(0,12),'2025':(12,24),'2026':(24,34),'gen_ott24':(0,10),'gen_ott25':(12,22)}
def yy(i,j):return (dt[j]-dt[i]).days/365.2425
def rate(a,i,j):return 100*np.expm1(a[:,i:j].sum(1)/(yy(i,j) if j-i>12 else 1))
def med(x):return np.median(x)
a=load('mesi');a['anno']=a.mese.str[:4]
stats=load('periodi')
stat=stats.groupby(['area','insieme','sc','periodo','k'])[['rendimento','dd','sharpe','ordini','stop','costi','scambi','fine']].median().reset_index()
save('conti',stat)
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
mult=np.array([np.bincount(h,minlength=34) for h in idx])
pairs=[('D','R'),('XB','R'),('RP','R'),('DP','RP'),('DG','DP'),('S','DG'),('D','S'),('X','S'),('XB','X'),('D','DF'),('D','N'),('N','R'),('DP','NP'),('NP','RP'),('XB','D')]
data=[];omit=[];months=[];boots=[];band=[];cum=[]
for (m,scope,sc),z in a.groupby(['area','insieme','sc']):
 q=np.load(p/f'conti_FULL_{m}.npz');dt=pd.DatetimeIndex(q['dates'])[q['mo']+int(q['start'])];q.close()
 t=z.pivot(index=['k','g'],columns='mese',values='log');names=t.index.levels[0]
 v={k:t.loc[k].values for k in names}
 assert all(x.shape[1]==34 for x in v.values())
 for k in ('R','D','XB'):
  nav=np.exp(np.c_[np.zeros(len(v[k])),v[k].cumsum(1)])*10000
  for d,l in zip(dt,nav.T):cum.append([m,scope,sc,k,str(d.date()),med(l),np.quantile(l,.1),np.quantile(l,.9)])
 for k,h in pairs:
  if k not in v or h not in v:continue
  key=[m,scope,sc,k,h];x,y=v[k],v[h];diff=x-y
  for name,(i,j) in periods.items():
   t1=rate(x,i,j);t0=rate(y,i,j);delta=t1-t0;lg=100*diff[:,i:j].sum(1)
   data.append(key+[name,len(x),med(t1),med(t0),med(delta),sum(delta>1e-8),np.quantile(delta,.1),lg.mean(),med(lg)])
  if h!='R' or k not in ['D','XB'] or sc not in ['base','ritardo']:continue
  boot=100*np.median(np.expm1((x@mult.T)/yy(0,34))-np.expm1((y@mult.T)/yy(0,34)),0)
  boots.append(boot);band.append(key+[med(rate(x,0,34)-rate(y,0,34))])
  for i,t0 in enumerate(t.columns):
   dx=100*(np.expm1(x[:,i])-np.expm1(y[:,i]))
   months.append(key+[t0,med(dx),sum(dx>1e-8),diff[:,i].mean()*100,med(np.expm1(x[:,i]))*100,med(np.expm1(y[:,i]))*100])
  for name,(i,j) in [('totale',(0,34)),('2026',(24,34))]:
   def drop(leave):
    mask=np.arange(i,j);mask=mask[~np.isin(mask,leave)]
    years=np.diff(dt.values).astype('timedelta64[D]').astype(int)[mask].sum()/365.2425
    def val(z):return 100*np.expm1(z[:,mask].sum(1)/(years if name=='totale' else 1))
    u=val(x)-val(y)
    return med(u),sum(u>1e-8),100*diff[:,mask].sum(1).mean()
   top=np.argsort(-diff[:,i:j].mean(0),kind='stable')[:3]+i
   for label,idx0 in [('top1',top[:1]),('top3',top),('apr_mag26',[27,28])]+[(t.columns[u],[u]) for u in range(i,j)]:
    omit.append(key+[name,label,' '.join(t.columns[idx0]),*drop(idx0)])
pre='area insieme sc k contro '
save('confronti',data,pre+'periodo n candidato controllo delta vinti p10 media_log mediana_log')
save('omissioni',omit,pre+'periodo caso tolti delta vinti media_log')
save('mensili',months,pre+'mese delta vinti media_log candidato controllo')
save('andamento',cum,'area insieme sc k data mediana p10 p90')
boot=np.array(boots);s=boot.std(1,ddof=1);point=np.array([t[-1] for t in band])
assert (s>1e-8).all() and len(s)==24
critical=np.quantile(np.max(abs((boot-point[:,None])/s[:,None]),axis=0),.95)
save('intervalli',[b+[e,critical,b[-1]-critical*e,b[-1]+critical*e] for b,e in zip(band,s)],pre+'delta se fattore inf sup')
# Selezione, tutte le decisioni e intersezione completa per la coppia
s=load('scelte');c=load('copertura')
s['anno']=s.mese.str[:4];c['anno']=c.mese.str[:4]
s['top']=np.where(s.valutabile>0,s.percentile>=90,np.nan)
s['pos']=np.where(s.valutabile>0,s.rendimento>0,np.nan)
s['rval']=s.rendimento.where(s.valutabile>0)
s['extra']=s.sopra_mediana.where(s.valutabile>0)
s['p90']=s.rval.clip(upper=s.merge(c,on=['area','insieme','lag','mese','g'],sort=False,validate='m:1').p90)
f=['area','insieme','lag','anno']
b=s.groupby(f+['k']).agg(scelte=('ticker','size'),distinti=('ticker','nunique'),valide=('valutabile','sum'),eleggibili=('eleggibile','sum'),rango=('percentile','mean'),top10=('top','mean'),positive=('pos','mean'),media=('rval','mean'),mediana=('rval','median'),extra=('extra','mean'),limitata=('p90','mean')).reset_index()
save('qualita',b)
save('copertura',c.groupby(f).agg(eventi=('g','size'),stesse=('stessa','sum'),comuni=('comuni','sum'),nR=('nR','sum'),nD=('nD','sum'),eleggibili=('eleggibili','sum'),valutabili=('valutabili','sum'),p90=('p90','mean'),centro=('centro','mean')).reset_index())
def cambio(g):
 t=g.groupby('mese').ticker.apply(set).sort_index().tolist()
 return sum(u!=v for u,v in zip(t,t[1:]))
save('rotazioni',s[s.lag==0].groupby(['area','insieme','k','g'])[['ticker','mese']].apply(cambio).rename('cambi').reset_index().groupby(['area','insieme','k']).cambi.agg(['median','min','max']).reset_index())
b=s[s.k.isin(['D','R'])].groupby(f+['g','mese','k'])[['valutabile','rval','p90','percentile']].agg({'valutabile':'sum','rval':'mean','p90':'mean','percentile':'mean'}).unstack()
b=b.loc[b.valutabile.min(1).eq(2)&b.valutabile.notna().all(1)]
pairs0=pd.DataFrame({k:b[k].D-b[k].R for k in ['rval','percentile','p90']})
pairs0['vittorie']=pairs0.rval>1e-8;pairs0['pari']=pairs0.rval.abs()<=1e-8
pairs0['n']=1
save('coppie',pairs0.groupby(f).agg({'rval':['mean','median'],'percentile':'mean','p90':'mean','vittorie':'sum','pari':'sum','n':'sum'}).set_axis(['media','mediana','rango','con_tetto_p90','vittorie','pari','n'],axis=1).reset_index())
# Identità logaritmica per linea e periodo, con tutti i gruppi, anche quando il titolo non compare.
t=load('contributi');t['anno']=t.mese.str[:4]
cat=pd.read_csv('W25/privato/universo.csv',keep_default_na=False).rename(columns={'market':'area'})
t=t.merge(cat[['area','ticker','symbol','indice']],on=['area','ticker'],validate='m:1')
t['tema']=np.select([t.indice.str.contains('^(?:msci|ftse) korea '),t.indice.str.contains('gold miners|commodity producers gold')],['Corea','Auriferi'],'Altre')
rows=[];excl=[];themes=[];recon=[]
for (m,scope,sc,yr),z in t.groupby(['area','insieme','sc','anno']):
 n=z.g.nunique()
 for k in ['D','XB']:
  key=[m,scope,sc,k,yr]
  grp=z.pivot_table(index='g',columns=['k','ticker'],values='netto',aggfunc='sum',fill_value=0)
  g1,g2=grp[k].align(grp.R,axis=1,fill_value=0)
  delta=g1-g2
  rank=delta.mean().sort_values(ascending=False);gg=delta.sum(1)
  other=a[(a.area==m)&(a.insieme==scope)&(a.sc==sc)&(a.anno==yr)].groupby(['g','k']).log.sum().unstack()
  np.testing.assert_allclose(gg,100*(other[k]-other.R),atol=1e-8)
  for col in ['ticker','indice','tema']:
   tab=z.pivot_table(index=col,columns='k',values='netto',aggfunc='sum',fill_value=0)/n
   tab['diff']=tab[k]-tab.R
   for label,v0 in tab.sort_values('diff',ascending=False).iterrows():
    rows.append(key+[col,label,v0[k],v0.R,v0['diff']])
    if col=='tema' and m=='TR':themes.append(key+[label,v0[k],v0.R,v0['diff']])
  for j in [1,3]:
   q0=delta.drop(columns=rank.index[:j]).sum(1)
   excl.append(key+[j,gg.mean(),rank.iloc[:j].sum(),q0.mean(),q0.median(),sum(q0>0)])
  # Quote del contributo netto favorevole, suddiviso a livello di singolo strumento e gruppo.
  good=(delta>0);gain=(g1.clip(lower=0)-g2.clip(lower=0));avoid=(g1.clip(upper=0)-g2.clip(upper=0))
  assert np.max(abs((gain+avoid-delta).values))<1e-9
  fees=z.groupby('k').commissioni.sum()/n
  recon.append(key+[gain.sum(1).mean(),avoid.sum(1).mean(),gg.mean(),fees[k]-fees.R])
save('attribuzioni',rows,'area insieme sc k anno tipo voce candidato R delta',p)
save('temi',themes,'area insieme sc k anno tema candidato R delta')
save('esclusioni_contabili',excl,'area insieme sc k anno n totale top media_residua mediana_residua vinti')
save('fonti',recon,'area insieme sc k anno variazione_guadagni variazione_perdite totale di_cui_commissioni')
print('Bande simultanee',len(band),critical,'Escludono 0',sum(abs(point)>s0 for s0,point in zip(critical*boot.std(1,ddof=1),point)))
