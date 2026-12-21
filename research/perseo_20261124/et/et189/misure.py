"""Calcolo dagli eseguiti riconciliati. Nessun addestramento. Indici privati per titoli e famiglie."""
import numpy as np,pandas as pd,sys
from pathlib import Path
H=Path(__file__).resolve().parent
P=H.parent/'tmp189';OUT=H/'out'
EPS=1e-12
def save(d,k):
 d.to_csv(k,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(k).endswith('.gz') else None)
def med(a):return np.median(a,axis=0)
def draw(v):
 high=np.maximum.accumulate(v,1);gap=1-v/high
 valley=gap.argmax(1);j=np.arange(len(v))
 peak=np.where((np.arange(v.shape[1])<=valley[:,None])&(v==high),np.arange(v.shape[1]),-1).max(1)
 rec=np.where((np.arange(v.shape[1])>valley[:,None])&(v>=high[j,valley,None]),np.arange(v.shape[1]),v.shape[1]).min(1)
 return gap.max(1),peak,valley,rec
def filters(x,full=False):
 idx=0 if full else 9
 cg=x[:,:,:,idx];dd=x[:,:,:,idx+1];v=cg[:,:,0]
 above=cg-cg[:,:1];worse=(dd-dd[:,:1]).max(2)
 logs=x[:,:,0,(17 if full else 41):75];delta=logs-logs[:,:1]
 rem=delta.sum(-1)-np.maximum(np.sort(delta)[:,:,-3:],0.).sum(-1)
 risk=worse<=.01+EPS;stress=above[:,:,1:].min(-1)>=-EPS
 ok=(above[:,:,0]>=.01-EPS)&risk&stress&(rem>EPS)&(v>=v[:,1:2]-EPS)
 return ok,risk,stress,worse,rem
def run(m):
 data=np.load(P/f'percorsi_{m}.npz');dates=data['dates'];months=data['months'];ts=months[24:]
 datesm=dates[ts[:-1]];dur=np.diff(dates[ts].astype('datetime64[D]')).astype(int)
 raw=data['nav'];N=raw[:,:,:,ts[0]:];x=data['orig'];A=data['contrib'];L=data['labels'];SC=data['scenari'];fam=data['family']
 G=np.unique(fam);F=np.zeros((*A.shape[:2],G.max()+1))
 for f,g in enumerate(fam):F[:,:,g]+=A[:,:,f]
 logs=x[:,:,0,41:75]
 np.testing.assert_allclose(A.sum(2),logs.sum(2),atol=1.e-10,rtol=0)
 np.testing.assert_allclose(np.diff(np.log(raw[:,:,:,ts]),axis=-1),x[:,:,:,41:75],atol=1.e-12)
 np.testing.assert_allclose(np.expm1(logs.sum(2)*365.2425/dur.sum()),x[:,:,0,9],atol=1.e-12)
 checks,risk,stress,worse,rest=filters(x);full=filters(x,True)[0]
 assert L.tolist()==['UNICA','F7','E14','E0013','DIN','UNICA+O_7']
 assert str(dates[ts[0]])=='2024-01-02' and str(dates[-1])=='2026-11-02'
 # Rischio e capitale, con censura a destra per i mancati recuperi.
 riskrows=[];keyrows=[];dr=[];months_out=[];isolate=[];attr=[];proof=[];scores=[];profiles=[]
 groups=dict(panieri=np.arange(90),catalogo=np.array([90]))
 cases=[(1,0),(2,0),(3,0),(4,0),(5,0),(3,2)]
 def tags(c,b):return dict(area=m,strategia=L[b],riferimento=L[c])
 for sc in range(4):
  for b in range(6):
   paths=N[:,b,sc];loss,peak,valley,rec=draw(paths);sz=paths.shape[1]
   np.testing.assert_allclose(loss,x[:,b,sc,10],rtol=0,atol=1.e-12)
   dist={f'peggio{h}':(1-paths[:,h:]/paths[:,:-h]).max(1) for h in (1,5,21)}
   day=1-paths[:,1:]/paths[:,:-1];k=int(np.ceil(day.shape[1]*.05))
   dist['ES5']=np.sort(day)[:,-k:].mean(1)
   dist['DD']=loss
   px=np.empty(91)
   for i in range(91):
    t0=ts[0]+peak[i];t1=ts[0]+valley[i];t2=ts[0]+rec[i]
    px[i]=paths[i,-1]/paths[i,peak[i]]-1
    dr.append([m,i,L[b],SC[sc],dates[t0],dates[t1],dates[t2] if rec[i]<sz else '',min(sz-1,rec[i])-peak[i],px[i],*[a[i] for a in dist.values()]])
   for g,q in groups.items():
    u=x[q,b,sc];ref=x[q,0,sc];ok=rec[q]<sz
    item=dict(area=m,gruppo=g,strategia=L[b],scenario=SC[sc],n=len(q),cagr=med(u[:,9]),delta=med(u[:,9])-med(ref[:,9]),ddExMed=med(u[:,10]-ref[:,10]),entroDD=int(np.sum(u[:,10]-ref[:,10]<=.01+EPS)),recuperati=int(ok.sum()),nGiorniCoda=k,ordini=med(u[:,11]),rotazione=med(u[:,12]),costi=med(u[:,13]),stop=med(u[:,14]),modifiche=med(u[:,75]))
    for k0,values in dist.items():
     item[k0]=med(values[q]);item[k0+'_p90']=np.quantile(values[q],.9);item[k0+'_max']=values[q].max()
    if g=='catalogo':item.update(picco=dates[ts[0]+peak[-1]],minimo=dates[ts[0]+valley[-1]],recupero=dates[ts[0]+rec[-1]] if ok[0] else 'aperto',daPicco=px[-1])
    riskrows.append(item)
 save(pd.DataFrame(dr,columns='area j strategia scenario picco minimo recupero seduteDalPicco daPicco peggio1 peggio5 peggio21 ES5 DD'.split()),P/f'code_{m}.csv.gz')
 # Per scenario e gruppo ricostruire gli stress su una griglia comune. Ripetizioni evitate per identità esatte.
 exc=pd.read_csv(P/f'esclusioni_{m}.csv.gz',float_precision='round_trip')
 assert not exc.duplicated(['j','b','sc','tipo','tag','c']).any()
 for g,q in groups.items():
  g0=q[0];xc=exc[exc.j.isin(q)].copy();xc['j']-=g0
  for sc in (range(4) if g=='catalogo' else [0]):
   Y=x[q,:,sc,9];dd=x[q,:,sc,10];cuts=xc[xc.sc==sc]
   equity=cuts[cuts.tipo=='etf'];multi=cuts[cuts.tipo=='famiglia']
   # Per la famiglia con un solo titolo attivo riciclare l'esclusione del titolo, per più titoli usare il ricalcolo collettivo.
   equity=equity.copy();equity['fam']=fam[equity.tag.to_numpy()]
   singles=equity[~equity.duplicated(['j','b','fam'],keep=False)].copy()
   singles['tag']=singles.fam
   families=pd.concat([singles,multi],ignore_index=True)
   assert len(families)==len(equity.drop_duplicates(['j','b','fam'])) and not families.duplicated(['j','b','tag']).any()
   def cube(tab):
    tag=np.sort(tab.tag.unique());ar=np.broadcast_to(Y[:,:,None],(*Y.shape,len(tag))).copy();d0=np.broadcast_to(dd[:,:,None],ar.shape).copy()
    if len(tab):
     loc=(tab.j.to_numpy(),tab.b.to_numpy(),np.searchsorted(tag,tab.tag))
     ar[loc]=tab.cagr;d0[loc]=tab.dd
    return tag,ar,d0
   cubes={'etf':cube(equity),'famiglia':cube(families)}
   for b,c in cases:
    br=dict(**tags(c,b),gruppo=g,scenario=SC[sc])
    old=Y[:,b]-Y[:,c];adv=med(Y[:,b])-med(Y[:,c])
    item=dict(**br,n=len(q),cagr=med(Y[:,b]),baseRef=med(Y[:,c]),delta=adv,appaiato=med(old),vince=int((old>EPS).sum()))
    individual={'originale':old}
    for kind in ['etf','famiglia','mese','avviso' if b==5 else 'piano']:
     if kind=='piano' and b==1:continue
     variable=kind
     if kind=='mese':
      if sc:continue
      ll=logs[q]
      tag=ts[:-1]
      ar=np.expm1((ll.sum(2)[:,:,None]-ll)*365.2425/(dur.sum()-dur))
     elif kind in cubes:tag,ar,d0=cubes[kind]
     else:
      day=cuts[(cuts.tipo==kind)&(cuts.b==b)&(cuts.c==c)]
      if not len(day):
       tag=np.array([-1]);ar=Y[:,:,None];d0=dd[:,:,None]
      else:tag,ar,d0=cube(day)
      variable='decisione'
     delta=ar[:,b]-ar[:,c];dv=med(ar[:,b])-med(ar[:,c]);worst=dv.argmin()
     individual[variable]=np.minimum(delta.min(1),old) if kind!='mese' else delta.min(1)
     ktag=int(tag[worst]);isdate=kind in ['piano','avviso','mese']
     def display(u):
      if u<0:return 'nessuna'
      return dates[u] if isdate else ('T' if kind=='etf' else 'F')+str(u).zfill(4)
     item.update({variable+'Min':dv[worst],variable+'Id':display(ktag),variable+'Pos':int((individual[variable]>EPS).sum()),variable+'N':int((tag>=0).sum())})
     if not isdate:
      # Le contribuzioni logaritmiche sono medie dei conti, anche per i non esposti.
      if sc==0:
       h=(A if kind=='etf' else F)[q];a=(h[:,b]-h[:,c]).mean(0)
       picks=np.argsort(-a);tot=a[a>0].sum()
       attr.append(dict(**br,tipo=kind,logMedio=a.sum(),top=display(picks[0]),contributo=a[picks[0]],residuo=a.sum()-a[picks[0]],quotaPositiva=a[picks[0]]/tot if tot>EPS else 0,top3Pos=np.maximum(a[picks[:3]],0).sum()/tot if tot>EPS else 0))
     for i,u in enumerate(tag):
      if u<0:continue
      affected=((abs(ar[:,b,i]-Y[:,b])>EPS)|(abs(ar[:,c,i]-Y[:,c])>EPS)).sum()
      isolate.append(dict(**br,tipo=kind,id=display(u),attivi=affected,delta=dv[i],vince=(delta[:,i]>EPS).sum(),nuovo=med(ar[:,b,i]),confronto=med(ar[:,c,i]),entroDD=(d0[:,b,i]-d0[:,c,i]<=.01+EPS).sum() if kind!='mese' else np.nan))
    if sc==0:
     # Le tre omissioni comuni differiscono da quelle scelte per singolo conto.
     ll=logs[q];meanlog=(ll[:,b]-ll[:,c]).mean(0);order=np.argsort(-meanlog,kind='stable')
     horizon=dict(**br)
     for top in (1,3):
      rm=order[:top][meanlog[order[:top]]>EPS];ok=~np.isin(np.arange(34),rm)
      z=med(np.expm1(ll[:,:,ok].sum(2)*365.2425/dur[ok].sum()))
      horizon[f'senza{top}']=z[b]-z[c];horizon[f'mesi{top}']=' '.join(datesm[rm])
     for w in [12,24]:
      win=[]
      for t in range(35-w):
       z=med(np.expm1(ll[:,:,t:t+w].sum(2)*365.2425/dur[t:t+w].sum()))
       win.append(z[b]-z[c])
      horizon[f'vince{w}']=int((np.array(win)>EPS).sum());horizon[f'min{w}']=min(win)
     for year,st,end in [(2024,0,12),(2025,12,24),(2026,24,34)]:
      z=med(np.expm1(ll[:,:,st:end].sum(2)));horizon[f'r{year}']=z[b];horizon[f'rif{year}']=z[c];horizon[f'd{year}']=z[b]-z[c]
     months_out.append(horizon)
     for label,idx in [('totale',np.arange(len(q)))]+([(str(t),np.arange(s,s+30)) for s,t in [(0,40),(30,60),(60,80)]] if g=='panieri' else []):
      ix=q[idx];keep=checks[ix,b].copy()
      a=dict(**br,taglia=label,n=len(ix),cagr=med(Y[idx,b]),delta=med(Y[idx,b])-med(Y[idx,c]),vittorie=(old[idx]>EPS).sum(),dd=med(dd[idx,b]),entroRischio=risk[ix,b].sum(),stress=stress[ix,b].sum(),treMesi=(rest[ix,b]>EPS).sum(),filtriU=keep.sum(),cagr58=med(x[ix,b,0,0]),passa58=full[ix,b].sum())
      for kind,arr in individual.items():
       a['filtriE_'+kind]=int((keep&(arr[idx]>EPS)).sum())
      for arr in individual.values():keep&=arr[idx]>EPS
      a['resistono']=keep.sum();scores.append(a)
     for i,j in enumerate(q):proof.append([j,b,c,bool(checks[j,b]),worse[j,b],rest[j,b],*[individual.get(a,np.full(len(q),np.nan))[i] for a in ('originale','etf','famiglia','mese','decisione')]])
    keyrows.append(item)
 for name,rows in [('rischio',riskrows),('sensibilita',keyrows),('tempo',months_out),('attribuzione',attr),('selezione',scores),('dettagli',isolate)]:
  df=pd.DataFrame(rows);save(df,OUT/(f'{name}_{m}.csv'+('.gz' if name=='dettagli' else '')))
 save(pd.DataFrame(proof,columns='j b c passaU maxDiffDD logResiduo delta etf famiglia mese decisione'.split()),P/f'soglie_{m}.csv.gz')
 print(m,'ok',len(isolate),flush=True)
if __name__=='__main__':
 for m in (sys.argv[1:] or ['TR','USA','EU']):run(m)
