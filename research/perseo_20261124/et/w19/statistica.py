"""Confronti appaiati. I 30 panieri non sono ripetizioni indipendenti."""
from pathlib import Path
import numpy as np,pandas as pd
W=Path('W19');P=W/'privato'
ms=['TR','USA','EU'];gs=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
keys=[k[:-4] for k in np.load('W10/TR_obiettivi.npz').files if k.endswith('_ids')]
base=keys+['G','L','S','G9','C','M']
def save(rows,cols,path):
 df=pd.DataFrame(rows,columns=cols.split())
 df.to_csv(path,index=False,float_format='%.10g')
 return df
def readfiles(d):
 return pd.concat([pd.read_csv(x) for x in sorted((P/d).glob('*/*.csv'))],ignore_index=True)
def core():
 b=pd.concat([pd.read_csv(P/'ris'/g/'B.csv') for g in gs],ignore_index=True)
 assert len(b)==93*19 and not b.duplicated(['area','gruppo','metodo']).any()
 b.to_csv(P/'base.csv',index=False)
 rows=[];ci=[];quarter=[]
 compare=[(s,keys[0]) for s in ['G','L','S','C','G9']]+[('G','M'),('S','G'),('C','G')]
 # Confronti delle 13 fisse come famiglia distinta, nessun valore di promozione.
 extra=[(k,'G') for k in keys]
 rng=np.random.default_rng(19027)
 idx=(rng.integers(0,34,(10000,6,1))+np.arange(6))%34;idx=idx.reshape(-1,36)[:,:34]
 counts=np.stack([np.bincount(i,minlength=34) for i in idx])
 for m in ms:
  z=np.load('W16/'+m+'_ris.npz');d=pd.DatetimeIndex(z['dates']);mo=z['mo'][48:]
  years=(d[mo[-1]]-d[mo[0]]).days/365.2425
  l=[]
  for g in gs:
   with np.load(P/'ris'/g/(m+'_B.npz')) as x:
    y=np.array([x[k][x['mo']] for k in base])
    l.append(np.diff(np.log(y),axis=1))
    for k,v in zip(base,y):
     for i,value in enumerate(v):quarter.append([m,g,k,str(d[mo[i]].date()),value])
  l=np.array(l)
  a=b[b.area==m].pivot(index='gruppo',columns='metodo',values='CAGR').loc[gs,base].values
  np.testing.assert_allclose(100*np.expm1(l.sum(-1)/years),a,rtol=0,atol=1.e-9)
  dd=b[b.area==m].pivot(index='gruppo',columns='metodo',values='maxDD').loc[gs,base].values
  for i,k in enumerate(base):
   v=a[1:,i];q=b[(b.area==m)&(b.metodo==k)&(b.gruppo!='FULL')]
   rows.append([m,k,a[0,i],dd[0,i],np.median(v),np.quantile(v,.1),np.min(v),sum(v<0),np.median(dd[1:,i]),dd[1:,i].min(),q.Sharpe.median(),q.costi.median(),q.ordini.median(),sum(v>a[1:,0]+1e-10),sum(v>a[1:,13]+1e-10),*(q['anno'+str(k)].median() for k in (24,25,26))])
  sims=100*np.expm1((counts@l.reshape(-1,34).T/years).reshape(-1,len(gs),len(base)))
  for iss,comparisons in [('principali',compare),('fissi',extra)]:
   ii=[base.index(c[0]) for c in comparisons];jj=[base.index(c[1]) for c in comparisons]
   di=a[:,ii]-a[:,jj];dist=sims[:,:,ii]-sims[:,:,jj]
   for typ,obs,sample,rounds in [('completo',di[0],dist[:,0],di[:1]),('panieri',np.median(di[1:],0),np.median(dist[:,1:],axis=1),di[1:])]:
    sd=sample.std(0,ddof=1);radius=np.quantile(np.max(np.abs((sample-obs)/np.maximum(sd,1e-10)),axis=1),.95)*sd
    for j,(f,t) in enumerate(comparisons):
     ci.append([m,typ,iss,f,t,obs[j],obs[j]-radius[j],obs[j]+radius[j],*(np.percentile(sample[:,j],[2.5,97.5])),(rounds[:,j]>1e-10).sum(),len(rounds)])
 save(rows,'area metodo completo DD_completo mediana p10 minimo negativi DD_mediano DD_peggiore Sharpe_mediano costi_mediani ordini_mediani batte_fisso batte_G med2024 med2025 med2026',W/'base.csv')
 save(ci,'area gruppo famiglia A B delta simult_inf simult_sup punt_inf punt_sup vittorie n',W/'confronti.csv')
 save(quarter,'area gruppo metodo data nav',P/'nav_mesi.csv')
def scenarios():
 a=readfiles('ris');i=readfiles('isolato')
 assert len(a)==93*19+1860*24 and len(i)==1860*24
 cols=['gruppo','area','scenario','metodo']
 for d in [a,i]:assert not d.duplicated(cols).any() and d.erroreNAV.max()<1e-6 and d.cassaMin.min()>=-1e-6
 a.to_csv(P/'conti.csv',index=False);i.to_csv(P/'isolati.csv',index=False)
 x=a.set_index(cols).CAGR.reindex(i.set_index(cols).index)
 dist=(x-i.set_index(cols).CAGR).abs().reset_index()
 assert dist[dist.metodo.isin(keys[:-1]+['G9','G90'])].CAGR.max()<1e-9
 i=i[i.area.isin(ms)]
 exp=[];full=[];rob=[];cols1=['gruppo','area','scenario']
 for label,data in [('insieme',a),('isolata',pd.concat([a[a.scenario=='B'],i]))]:
  tab=data.pivot(index=cols1,columns='metodo',values='CAGR')
  for m in ms:
   df=tab.xs(m,level='area');orig=df.xs('B',level='scenario')
   for tag,group in df.groupby(level='scenario'):
    h=group.droplevel('scenario');fixed=h[keys].min(axis=1)
    if tag=='B':h=h[base]
    for k in h.columns:
     if k.endswith('0'):continue
     v=h[k];u=v.drop('FULL')
     exp.append([label,m,tag,k,v['FULL'],u.median(),u.quantile(.1),u.min(),(u<0).sum(),(u>h.G.drop('FULL')+1e-10).sum(),(u-orig.loc[u.index,k]).median(),(u<h.loc[u.index,keys].min(axis=1)-1e-10).sum()])
    for k in ['G','L','S','G9','M']:
     if tag=='B':continue
     for g in gs:
      val=h.loc[g,k];old=orig.loc[g,k];cross=h.loc[g,k+'0']
      full.append([label,m,g,tag,k,old,cross,val,cross-old,val-cross,val-old,fixed[g],(h.loc[g,keys]>0).sum(),int(val<fixed[g]-1e-10)])
   for line,cond in [('base',lambda t:t=='B'),('ex_ante',lambda t:t[0] in 'EFS'),('ex_post',lambda t:t.startswith('X'))]:
    d=df.loc[[cond(t) for t in df.index.get_level_values(1)]]
    for what,x in [('completo',d.loc[['FULL']]),('panieri',d.drop('FULL'))]:
     for k in base:
      v=x[k];lo=x[keys].min(axis=1);better=v-x.G
      rob.append([label,m,what,line,k,len(v),v.median(),v.quantile(.1),v.min(),(v<0).sum(),(v<lo-1e-10).sum(),((v<0)&(lo>0)).sum(),(better>1e-10).sum(),better.median()])
 out=save(full,'prova area gruppo scenario metodo base stessa_scelta nuova_scelta delta_catalogo delta_selettore delta_totale minimo13 positivi13 sotto_minimo',P/'effetti.csv')
 save(exp,'prova area scenario metodo completo mediana p10 minimo negativi batte_G delta_mediano sotto_minimo',P/'scenari.csv')
 save(rob,'prova area gruppo test metodo n mediana p10 minimo negativi sotto_minimo negativo_con_13_positivi batte_G delta_G',P/'robustezza.csv')
 x=out[(out.metodo=='G')&(out.prova=='insieme')]
 r=[]
 for (m,t),d in x.groupby(['area','scenario']):
  f=d[d.gruppo=='FULL'].iloc[0];j=d[d.gruppo!='FULL']
  r.append([m,t,f.stessa_scelta,f.nuova_scelta,f.delta_selettore,j.nuova_scelta.median(),j.delta_catalogo.median(),j.delta_selettore.median(),(j.delta_selettore<-1e-10).sum(),(j.nuova_scelta<0).sum(),j.sotto_minimo.sum()])
 save(r,'area rimozione pieno_stessa_scelta pieno_nuova_scelta pieno_effetto_selettore mediana_panieri med_effetto_universo med_effetto_selettore selettore_peggiora negativi sotto_minimo',W/'esclusioni.csv')
 v=out.query("metodo=='G'").pivot(index=['area','scenario','gruppo'],columns='prova',values='nuova_scelta')
 diff=v.insieme-v.isolata
 print('Scarti per S11',diff.groupby(level=0).agg(['min','max','median',lambda x:(x.abs()>1e-10).sum()]))
 for path,df in [('robustezza',pd.DataFrame(rob,columns='prova area gruppo test metodo n mediana p10 minimo negativi sotto_minimo negativo_con_13_positivi batte_G delta_G'.split()))]:
  df.query("prova=='insieme'").to_csv(W/(path+'.csv'),index=False,float_format='%.9g')
 i.query("gruppo=='FULL' and area=='TR' and scenario=='X123'").to_csv(W/'T123.csv',index=False,float_format='%.10g')
 print('NAV',len(a),len(i),max(i.erroreNAV.max(),a.erroreNAV.max()))
if __name__=='__main__':
 import sys
 if 'solo_base' in sys.argv:core()
 else:core();scenarios()

