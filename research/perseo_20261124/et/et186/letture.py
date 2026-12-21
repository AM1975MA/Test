"""Prove abbinate nelle stesse sedute. L'analisi di precocità usa il futuro soltanto per misurare gli esiti."""
from origine import *
def avg(x,q):
 den=q.sum(0)
 return np.divide(np.where(q,x,0).sum(0),den,out=np.full(len(den),np.nan),where=den>0)
def med(x):
 return np.median(x) if len(x) else np.nan
def share(x,y):
 return x/y if y else np.nan
def top(score,ok,win,n):
 # Budget postumo. Peso frazionario in caso di pari merito alla soglia.
 if n==0:return np.nan
 s=score[ok];good=win[ok];z=np.partition(s,len(s)-n)[len(s)-n]
 return (good[s>z].sum()+good[s==z].mean()*(n-(s>z).sum()))/n
def stats():
 alerts=[];loss=[];monthly=[];cases=[];periods=[];comps=[]
 for m in M:
  ev=pd.read_csv(O/f'calendario_{m}.csv')
  ix=ev.ultimo.to_numpy().clip(min=0);new=ev.extra.to_numpy()&ev.primario.to_numpy()
  inp=np.load(T/f'input_{m}.npz');h=np.load(T/f'pred_{m}.npz')
  clock=ev.clock.to_numpy();kk=ev.k.to_numpy();nxt=ev.prossimo.to_numpy()
  following=np.isin(nxt,kk[ev.piano]);lead=nxt-kk
  assert (np.diff(kk)>0).all() and (lead>0).all()
  for phase,rows in [('verifica',VAL),('catalogo',[0]),('scelta',TRN)]:
   y=inp['Y'][rows];p=h['pred'][rows];hits=h['hits'][rows];era=h['rate'];early=inp['earliest'][rows]
   for j,label in enumerate(LABELS):
    col=[[0],[1,2],[3]][j];truth=y[:,:,col];fresh=p[:,:,col];old=fresh[:,ix]
    defined=np.isfinite(truth).all(2);ok=defined&np.isfinite(fresh+old).all(2)
    yes=np.max(truth,axis=2)==1
    dist=early if j==0 else np.full_like(early,5)
    before=following&(dist<lead)
    same=following&(dist==lead)
    err=np.stack([((v-truth)**2).mean(2) for v in (fresh,old,era[None,:,j,None])],axis=2)
    select=ok&new
    bydate=np.array([avg(x,select) for x in err.transpose(2,0,1)]).T
    bymo=pd.DataFrame(bydate).groupby(clock).mean().loc[START:START+33].to_numpy()
    loss.append([phase,m,label,new.sum(),np.sum(select.any(0)),select.sum(),(defined&new).sum(),*np.nanmean(bymo,0)])
    if phase=='verifica':
     assert np.isfinite(bymo).all(1).sum()>=33
     comps.append(bymo[:,0:1]-bymo[:,1:3])
     for mo,ar in enumerate(bymo):
      monthly.append([m,label,str(pd.Period(ordinal=START+mo,freq='M')),*(ar.tolist())])
    signal=hits[:,:,j];prev=signal[:,ix]
    score=np.max(fresh,2);stale=np.max(old,2)
    correct=yes.copy();cc=yes.copy()
    if j==1:
     side=fresh.argmax(2);ref=old.argmax(2);true=truth.argmax(2)
     correct&=(side==true)&(fresh[:,:,0]!=fresh[:,:,1]);cc&=(ref==true)&(old[:,:,0]!=old[:,:,1])
    for key,valid,z,w,pr in [
      ('extra',select,signal,correct,score),('fermo',select,prev,cc,stale),
      ('extraDisponibili',defined&np.isfinite(fresh).all(2)&new,signal,correct,score),
      ('M',defined&np.isfinite(fresh).all(2)&(ev.mensile&ev.primario).to_numpy(),signal,correct,score),
      ('PIANI',defined&np.isfinite(fresh).all(2)&(ev.piano&ev.primario).to_numpy(),signal,correct,score),
      ('W',defined&np.isfinite(fresh).all(2)&ev.primario.to_numpy(),signal,correct,score)]:
     a=valid&z;good=a&w;na=a.sum();ng=good.sum();nev=(yes&valid).sum();bt=good&before
     alerts.append([phase,m,label,key,valid.sum(),nev,na,ng,na-ng,share(ng,na),share(ng,nev),share(nev,valid.sum()),a.any(0).sum(),good.any(0).sum(),bt.sum(),(valid&yes&before).sum(),(good&same).sum(),(good&~following).sum(),med(np.broadcast_to(lead,a.shape)[bt]),med(dist[bt]),med((lead-dist)[bt]),(bt&~prev).sum(),(bt&~(prev&cc)).sum(),top(pr,valid,w,(signal&valid).sum()) if key in ['extra','fermo'] else np.nan])
    # Deduplicazione per intervallo di piano e conto. Disponibilità solo per valutazione, mai come filtro per il broker.
    for k in np.unique(nxt[new&following]):
     orig=(nxt==k)&new;common=select&orig
     occurred=(common&yes&before).any(1);alarm=(common&signal).any(1)
     good=(common&signal&correct&before).any(1);frozen=(common&prev&cc&before).any(1)
     periods.append([phase,m,label,int(k),common.any(1).sum(),occurred.sum(),alarm.sum(),good.sum(),frozen.sum(),(good&~frozen).sum(),(frozen&~good).sum()])
    if phase=='catalogo':
     for i in np.flatnonzero((select&signal)[0]):
      cases.append([m,label,ev.lettura[i],ev.pianoAttivo[i],score[0,i],stale[0,i],h['thr'][i,j],prev[0,i],correct[0,i],dist[0,i] if correct[0,i] else None,lead[i] if following[i] else None,bool(correct[0,i] and before[0,i])])
 save6(pd.DataFrame(alerts,columns='fase area compito lettura validi eventi avvisi veri falsi precisione copertura frequenza dateAvviso dateVere veriPrima eventiPrima veriAlPiano veriSenzaPiano medSedutePiano medSeduteEvento medAnticipoEsito nuoviPrima esclusiviPrima precPariNumero'.split()),'avvisi.csv')
 save6(pd.DataFrame(loss,columns='fase area compito extra dateUsate abbinati esiti aggiornato fermo frequenza'.split()),'brier.csv')
 save6(pd.DataFrame(monthly,columns='area compito mese aggiornato fermo frequenza'.split()),'brier_mesi.csv')
 save6(pd.DataFrame(periods,columns='fase area compito nuovoPianoK conti evento avviso vero veroFermo soloAggiornato soloFermo'.split()),'intervalli.csv.gz')
 pd.DataFrame(cases,columns='area compito lettura piano score precedente soglia segnalatoPrima corretto seduteEvento sedutePiano prima'.split()).to_csv(T/'esempi.csv',index=False)
 x=np.stack(comps).reshape(3,3,34,2).transpose(0,2,1,3).reshape(3,34,6)
 names=[k+'/'+l for k in LABELS for l in ['fermo','frequenza']]
 def sim(h):
  f=campiona(h)
  # Un mese senza confronto non ha peso, ogni mercato conserva lo stesso peso.
  v=np.stack([(f@np.nan_to_num(z))/(f@np.isfinite(z).astype(float)) for z in x])
  return banda(np.stack([v.mean(0),v[2]],axis=1),names,h)
 save6(pd.concat([sim(h) for h in [6,3,12]]),'bande_previsioni.csv')
 mask=np.isfinite(x).all((0,2));n=mask.sum();assert n==33
 def common_support(h):
  f=campiona(h,n)
  v=np.stack([f@z[mask]/n for z in x])
  return banda(np.stack([v.mean(0),v[2]],axis=1),names,h)
 save6(pd.concat([common_support(h) for h in [6,3,12]]),'bande_33mesi.csv')
if __name__=='__main__':stats()
