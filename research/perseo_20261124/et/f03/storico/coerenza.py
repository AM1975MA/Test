"""Verifiche F03 indipendenti, sui soli CSV pubblici del commit indice.
python coerenza.py > coerenza.csv. I risultati restano esplorativi.
"""
import base64,zlib,os,io,requests,tarfile,hashlib,gzip,json,csv,math,sys,re,warnings
import pandas as pd,numpy as np
rev="549e217f399f6c6a105cdb850c626179d2b6f22c"
url="https://codeload.github.com/AM1975MA/Test/tar.gz/"+rev
def readfiles():
 with requests.get(url,stream=True,timeout=140) as r:
  r.raise_for_status()
  with tarfile.open(fileobj=r.raw,mode='r|gz') as f:
   for item in f:
    path=item.name.partition('/')[2]
    if item.isfile() and path.lower().endswith(('.csv','.csv.gz')) and '/perseo_20261124/' in path:
     yield path,f.extractfile(item).read()
# Solo identità su campi esplicitamente disponibili. La convenzione che torna
# per una tabella è una diagnosi di compatibilità, non una conferma del metodo.
fields=['file','formula','confronti','scarti','max_abs','prima_riga_dati_in_disaccordo']
def inspect(path,b):
 if path.endswith('.gz'):b=gzip.decompress(b)
 if not b.strip():return []
 head=b.split(b'\n',1)[0].decode('utf-8-sig','replace').lower()
 if not re.search('cagr|final|init|brier|delta|precis|gross|nav|hits|alerts|observ|log|estim|totale|^ba|,ba|,tp|,tn|,tpr|profit|false|vince|bilanc|puo|rate|cum|win|mse|recall|balance|drawdown',head):return []
 if head.startswith('warning:'):return []
 sep=max(',;|\t',key=head.count)
 d=pd.read_csv(io.BytesIO(b),sep=sep,low_memory=False)
 d.columns=[str(x).lower().strip() for x in d.columns]
 if d.columns.duplicated().any() or d.empty:return []
 def have(keys):return all(c in d for c in keys.split())
 def col(c):return pd.to_numeric(d[c],errors='coerce').values.astype(float)
 out=[]
 def compare(label,actual,expected,amb=False):
  if isinstance(actual,str):
   if actual not in d:return
   actual=col(actual)
  a=np.asarray(actual,dtype=float);p=np.asarray(expected,dtype=float)
  ok=np.isfinite(a)&np.isfinite(p)
  if ok.sum()<2:return
  err=np.abs(a-p);bad=(err>(5.e-7+1.e-7*np.abs(a)))&ok;n=int(bad.sum())
  if amb and n>0:return
  out.append([path,label,int(ok.sum()),n,float('%.5g'%err[ok].max()),int(np.where(bad)[0][0])+1 if n else 0])
 def scale(label,actual,p):
  for factor in (1,100):
   if actual in d and np.nanmax(np.abs(p))>1.e-7:
    n=len(out);compare(label+(' x100' if factor==100 else ''),actual,p*factor,True)
    if n!=len(out):break
 with np.errstate(all='ignore'):
  # Evoluzione del capitale o del rendimento cumulato.
  if 'cagr' in d:
   g=col('cagr')
   if have('initial final years'):
    i,f,y=map(col,['initial','final','years'])
    compare('CAGR da capitale e anni','cagr',np.expm1(np.log(f/i)/y))
    compare('log da capitale','log',np.log(f/i))
   elif have('iniziale finale rendimento'):
    compare('rendimento da capitale','rendimento',col('finale')/col('iniziale')-1)
   if have('final y24 y25 y26'):compare('capitale da tre annuali','final',1e4*(1+col('y24'))*(1+col('y25'))*(1+col('y26')),True)
   if have('cagr calmar'):
    for c in ('maxdd','maxdd_sampled','maxdd_close','dd','max_drawdown','calo'):
     if c in d:compare('Calmar da CAGR e '+c,'calmar',g/abs(col(c)),True)
   for a in ('final','finale','terminal','capitale','capital','final_capital','final_10000','ending_nav','terminale','nav_finale'):
    if a not in d:continue
    for b0 in ('initial','iniziale','initial_capital','10000'):
     if b0=='10000' or b0 in d:break
    v=col(a)/(10000 if b0=='10000' else col(b0))-1
    for total in ('total','totale','cum','ret','net_return','cumulative'):scale(total+' da '+a+'/'+b0,total,v)
    if not have('initial final years') and np.isfinite(v).any():
     options=[]
     for x,y in [('start','end'),('inizio','fine'),('dal','al'),('first','last'),('begin','end'),('first_valuation','last_valuation')]:
      if have(x+' '+y) and d[x].dtype=='object':
       td=(pd.to_datetime(d[y],errors='coerce')-pd.to_datetime(d[x],errors='coerce')).dt.days.values
       options.extend([('giorni/'+str(year),td/year) for year in (365.2425,365.25,365)])
     for name,den in [('months',12),('mesi',12),('years',1),('sessions',252),('days',252)]:
      if name in d:options.append((name+'/'+str(den),col(name)/den))
     if '/equity/' in path or '/et/' in path:
      for m in (82,34,58):
       options.append((str(m)+' mesi',m/12))
      for x in ('2020-01-02','2024-01-02','2022-01-03'):
       for year in (365.2425,365.25,365):options.append((x+' 2026-11-02 /'+str(year),(pd.Timestamp('2026-11-02')-pd.Timestamp(x)).days/year))
     for desc,years in options:
      n=len(out);scale('CAGR da '+a+'/'+b0+' '+desc,'cagr',np.expm1(np.log1p(v)/years))
      if len(out)!=n:break
   for a in ('total','ret','cum','cumulative','period_return','totale'):
    if a not in d:continue
    for x,y in [('start','end'),('first_valuation','last_valuation'),('begin','end')]:
     if have(x+' '+y) and d[x].dtype=='object':
      td=(pd.to_datetime(d[y],errors='coerce')-pd.to_datetime(d[x],errors='coerce')).dt.days.values
      for year in (365.2425,365.25,365):compare('CAGR da '+a+' giorni/'+str(year),'cagr',np.expm1(np.log1p(col(a))*year/td),True)
   if 'annual_log' in d:compare('CAGR da log annuo','cagr',np.expm1(col('annual_log')),True)
  if have('tp fp tn fn'):
   tp,fp,tn,fn=map(col,'tp fp tn fn'.split());n=tp+fp+tn+fn
   compare('numerosità da matrice','n',n,True)
   scale('BA da matrice','ba',.5*(tp/(tp+fn)+tn/(tn+fp)))
   scale('accuratezza da matrice','accuracy',(tp+tn)/n)
   scale('recall da matrice','recall',tp/(tp+fn))
  if have('tp fp'):
   tp,fp=col('tp'),col('fp')
   scale('precision da TP e FP','precision',tp/(tp+fp))
   compare('allarmi da TP e FP','alerts',tp+fp,True)
   if 'positives' in d:scale('recall da TP e positivi','recall',tp/col('positives'))
  if have('hits alerts'):
   scale('precision da successi e allarmi','precision',col('hits')/col('alerts'))
   compare('falsi allarmi','false_alerts',col('alerts')-col('hits'),True)
  for a,b0 in [('tpr','tnr'),('recall_up','recall_down'),('up','down'),('negr','posr')]:
   if have(a+' '+b0):
    for k in ('ba','balanced','balanced_accuracy'):
     if k in d:
      z=col(a)+col(b0)
      if a=='negr' and 'midr' in d:compare('BA da tre recall',k,(z+col('midr'))/3,True)
      else:compare('BA da '+a+' '+b0,k,z/2,True)
  for u,v in [('right_up','right_dn'),('hit_up','hit_dn'),('tp','tn')]:
   if have('up dn '+u+' '+v):scale('BA da conteggi '+u+' '+v,'ba',(col(u)/col('up')+col(v)/col('dn'))/2)
  if have('win tie loss'):compare('n da vittorie pari sconfitte','n',col('win')+col('tie')+col('loss'),True)
  for a,b0,k in [('variante','base','delta'),('with_similarity','without_similarity','delta'),('chosen_edge','native_edge','edge_over_native'),('ba','base_ba','gain'),('auc','base_auc','dauc'),('base_brier','brier','dbrier'),('gross','cost','net'),('net','fee','gross'),('fin','ini','diff'),('cagr','cagr_parent','delta'),('end_nav','before','net_log_growth'),('uplift','baseline','delta')]:
   if have(a+' '+b0+' '+k):scale(k+' da '+a+' '+b0,k,col(a)-col(b0) if k!='net_log_growth' else np.log(col(a)/col(b0)))
  for v in ('cagr','maxdd','cum','total','dd','quota','totale_netto','brier','sharpe','sortino'):
   if 'delta_'+v not in d:continue
   for a,b0 in [(v,'base_'+v),(v,'u76_'+v),(v,v+'_base'),(v,v+'_u44'),(v+'_u103',v+'_u100'),(v+'_u105',v+'_base'),(v+'_variante',v+'_base')]:
    if have(a+' '+b0):scale('delta_'+v+' da '+a+' '+b0,'delta_'+v,col(a)-col(b0))
  if have('rmse mse'):compare('RMSE da MSE','rmse',np.sqrt(col('mse')),True)
  if have('tp tn false_alarm missed n'):compare('n da esiti','n',sum(map(col,'tp tn false_alarm missed'.split())),True)
  if have('rate n reversed'):scale('quota inversioni','rate',col('reversed')/col('n'))
  if have('positives n'):scale('prevalenza','prevalence',col('positives')/col('n'))
  if have('alerts n'):scale('copertura','coverage',col('alerts')/col('n'))
  if have('ret_sum priced'):scale('resa media','ret',col('ret_sum')/col('priced'))
  if have('fix errors'):scale('correzioni','ceff',col('fix')/col('errors'))
  if have('hit reversed'):scale('inversioni individuate','t',col('hit')/col('reversed'))
  if have('exact reversed'):scale('inversioni esatte','e',col('exact')/col('reversed'))
  if have('finale rendimento_totale'):compare('cumulato su capitale 10k','rendimento_totale',col('finale')/10000-1,True)
  if have('originari esclusi aggiunti attivi'):compare('attivi da origini e variazioni','attivi',col('originari')-col('esclusi')+col('aggiunti'),True)
  if have('tp tn false_alarm missed ba'):
   scale('BA da TP TN e due errori','ba',.5*(col('tp')/(col('tp')+col('missed'))+col('tn')/(col('tn')+col('false_alarm'))))
  if have('cagr0 cagr1 delta'):compare('CAGR1 meno CAGR0','delta',col('cagr1')-col('cagr0'),True)
  if have('stresspeggiore costo ritardo congiunto'):compare('stress peggiore','stresspeggiore',np.minimum.reduce([col('costo'),col('ritardo'),col('congiunto')]),True)
  if have('rischioaggiunto ddbase ddcosto ddritardo ddcongiunto'):compare('rischio aggiunto','rischioaggiunto',np.maximum.reduce([col('ddbase'),col('ddcosto'),col('ddritardo'),col('ddcongiunto')]),True)
  if have('f1 precision recall'):compare('F1 da precision e recall','f1',2*col('precision')*col('recall')/(col('precision')+col('recall')),True)
  if have('vincenti mesi_selezionati tasso'):scale('quota successi','tasso',col('vincenti')/col('mesi_selezionati'))
  if have('step1 step2 incremento'):compare('incremento','incremento',col('step2')-col('step1'),True)
  if have('segnali corretti accuratezza'):scale('quota corretti','accuratezza',col('corretti')/col('segnali'))
  if have('n tp tn accuracy'):scale('accuratezza','accuracy',(col('tp')+col('tn'))/col('n'))
  if have('n correct accuracy'):scale('accuratezza','accuracy',col('correct')/col('n'))
  if have('n losses prevalence'):scale('quota perdite','prevalence',col('losses')/col('n'))
  if have('n n_acc n_rev acc'):scale('accelerazioni','acc',col('n_acc')/col('n'))
  if have('n n_acc n_rev rev'):scale('inversioni','rev',col('n_rev')/col('n'))
  if have('n positive negative'):compare('somma segni','n',col('positive')+col('negative'),True)
  if have('giorni totale cagr'):compare('CAGR da rendimento e giorni','cagr',np.expm1(np.log1p(col('totale'))*365.2425/col('giorni')),True)
  if have('start end cagr initial terminal'):
   td=(pd.to_datetime(d.end,errors='coerce')-pd.to_datetime(d.start,errors='coerce')).dt.days.values
   compare('giorni contro durata','years',td/365.2425,True)
  if have('cagr stress peggiore costo ritardo congiunto'):compare('stress minimo','peggiore',np.minimum.reduce([col('costo'),col('ritardo'),col('congiunto')]),True)
  if have('n obs_small obs_same obs_rev'):compare('n da tre classi','n',col('obs_small')+col('obs_same')+col('obs_rev'),True)
 return out
def allchecks():
 out=[fields]
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  for path,b in readfiles():
   try:out.extend(inspect(path,b))
   except Exception as e:out.append([path,'lettura '+type(e).__name__,0,0,0,0])
 return out
def render(out):
 buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(out);return buf.getvalue()
if __name__=='__main__':print(render(allchecks()),end='')
