"""Separare esiti di rischio, azione ipotetica e azioni nel conto. Indicatori netti espressi in frazioni."""
from isolati import *
def avg(x):return np.mean(x) if x.size else np.nan
def share(x,y):return x/y if y else np.nan
def diag():
 counts=[];loss=[];monthly=[];episodes=[];agg=[];eventlog=[];differences=[]
 for m in M:
  ev=dates7(m);ix=ev.primario.to_numpy();ev=ev[ix];mo=ev.clock.to_numpy()-START
  iso=np.load(WORK/f'iso_{m}.npz');h=iso['h'][ix];ks=iso['k'][ix]
  isplan=np.isin(h,pd.read_csv(O/f'calendario_{m}.csv').query('piano').k)
  ret=iso['ret'][:,ix];vv=iso['vals'][:,ix];w=np.load(WORK/f'pred_{m}.npz')
  pred=w['pred'][:,ix];ref=w['rate'][ix];x=pred[:,:,0];d=w['pr'][:,ix];flags=w['flag'][:,:,ix]
  vals=vv[:,:,:,0];valid=np.isfinite(ret[:,:,1]);drop=(ret[:,:,0]<=-.03);end=(ret[:,:,1]<=-.03)
  assert (drop|~end).all()
  a=np.load(WORK/f'conti_{m}.npz');ac=a['attivita'][:,:,:,0][:,:,np.searchsorted(a['date'],ev.lettura)]
  old= np.load(T/f'input_{m}.npz');etfs=old['id'][:,ev.index,:2];targets=old['Y'][:,ev.index,1:3]
  # Supporto comune dei confronti, incluso il modello nullo.
  err=[('condizionale',np.where(drop,end.astype(float),np.nan),x,ref[:,0]),('congiunta',np.where(valid,end.astype(float),np.nan),x*d,d*ref[:,0])]
  for j,key in enumerate(['difesa','peso']):
   cols=[0] if j==0 else [1,2]
   err.extend([(key+'/media',vals[:,:,cols],pred[:,:,1:][:,:,cols],ref[:,1:][:,cols]),(key+'/zero',vals[:,:,cols],pred[:,:,1:][:,:,cols],0.)])
  mat=[]
  for key,truth,guess,null in err:
   na=(guess-truth)**2;nb=(null-truth)**2;ok=np.isfinite(na+nb)
   for phase,rows in [('verifica',VAL),('catalogo',[0]),('sviluppo',TRN)]:
    sel=ok[rows];aa=na[rows];bb=nb[rows];v=avg(aa[sel]);b=avg(bb[sel])
    loss.append([phase,m,key,sel.sum(),v,b,v-b,1-share(v,b)])
    if phase=='verifica':
     delta=aa-bb
     sums=[]
     for j in range(34):
      q=sel[:,mo==j];ar=delta[:,mo==j][q]
      sums.append([ar.sum(),len(ar)])
      monthly.append([m,key,MESI[24+j],ar.sum(),len(ar)])
     mat.append(sums)
  agg.append(mat)
  for phase,rows in [('verifica',VAL),('catalogo',[0]),('sviluppo',TRN)]:
   good=valid[rows]&np.isfinite(x[rows]+d[rows]);yes=end[rows];hit=drop[rows]
   flat=ret[rows,:,1]>=0
   for key in ['disponibili','R','P','N','RP','R_senza_P']:
    flag=flags[rows,ID('R' if key=='R_senza_P' else key)]<0 if key!='disponibili' else np.ones_like(good)
    if key=='R_senza_P':flag&=flags[rows,ID('P')]==0
    use=good&flag;nt=use.sum();nr=(use&hit).sum();ne=(use&yes).sum()
    counts.append([phase,m,key,good.sum(),(good&yes).sum(),nt,use.any(0).sum(),nr,ne,nr-ne,(use&hit&flat).sum(),nt-nr,share(ne,nt),share(ne,nr),share(ne,(good&yes).sum())])
   if phase=='sviluppo':continue
   loc=np.arange(90) if phase=='verifica' else np.array([90])
   for key in PR[1:]:
    flag=flags[rows,ID(key)];ad=ac[loc,ID(key)]
    for typ,ok in [('difesa',flag<0),('peso',flag>0)]:
     if not ok.any():continue
     comp=0 if typ=='difesa' else 1
     choose=np.maximum(flag,0);indexes=(np.arange(len(rows))[:,None],np.arange(len(ev)),choose)
     v=vv[rows][indexes]
     guess=pred[rows,: ,1:][indexes]
     advantage=targets[rows][np.arange(len(rows))[:,None],np.arange(len(ev)),np.clip(choose-1,0,1)]
     expected=np.where(flag==-1,-1,etfs[rows][np.arange(len(rows))[:,None],np.arange(len(ev)),np.clip(choose-1,0,1)]+1)
     assert ((ad==0)|(ad==expected)).all()
     for mode,mask in [('segnalati',ok),('attivati',ok&(ad!=0))]:
      sel=mask&np.isfinite(v[:,:,0])
      cats={'tutti':sel,'aPiano':sel&isplan,'aTempo':sel&~isplan,'aTempoNoStop':sel&~isplan&(v[:,:,9]==0)&(v[:,:,10]==0)}
      if typ=='difesa':cats.update(persistente=sel&yes,transitorio=sel&hit&~yes,recuperato=sel&hit&flat,senzaCalo=sel&~hit)
      else:cats.update(centrato=sel&(advantage==1),mancato=sel&(advantage==0))
      for label,s in cats.items():
       val=v[s];delta=val[:,0]
       episodes.append([phase,m,key,typ,mode,label,mask.sum(),len(delta),s.any(0).sum(),(val[:,5]>0).sum(),(val[:,6]>0).sum(),(val[:,9]>0).sum(),(delta>1.e-12).sum(),(delta< -1.e-12).sum(),avg(guess[s]),avg(delta),np.median(delta) if len(delta) else np.nan,avg(val[:,1]),avg(val[:,2]),avg(val[:,3]),avg(val[:,4]),avg(val[:,12]),avg(val[:,7])])
      if phase=='verifica' and mode=='attivati':
       for j in np.flatnonzero(mask.any(0)):
        sl=sel[:,j];val=v[sl,j,0]
        eventlog.append([m,key,typ,ev.lettura.iloc[j],mask[:,j].sum(),len(val),(val>0).sum(),avg(val),avg(guess[sl,j]),(sl&yes[:,j]).sum(),(sl&hit[:,j]&~yes[:,j]).sum()])
  for k,key in enumerate(PR[1:],1):
   ax=ac[:90,k];ot=ac[:90,ID('O')]
   differences.append([m,key,(ax<0).sum(),(ax>0).sum(),(ax!=0).any(0).sum(),((ax>0)&(ax==ot)).sum(),((ot>0)&(ax!=ot)).sum(),((ax>0)&(ax!=ot)).sum()])
 names=[i[0] for i in err]
 mat=np.array(agg)
 frames=[]
 for l in [6,3,12]:
  f=campiona(l)
  num=f@mat[:,:,:,0].reshape(-1,34).T;den=f@mat[:,:,:,1].reshape(-1,34).T
  assert (den>0).all()
  z=(num/den).reshape(len(f),3,len(names))
  frames.append(banda(np.stack([z.mean(1),z[:,2]],1),names,l))
 save7(pd.concat(frames),'bande_previsioni.csv')
 for name,rows,labels in [
 ('rischio.csv',counts,'fase area filtro supporto persistenti avvisi date cali persistentiColti transitori recuperati assenti precisione quotaSuCali copertura'),
 ('errori.csv',loss,'fase area compito n modello riferimento differenza riduzione'),
 ('errori_mesi.csv',monthly,'area compito mese sommaDelta n'),
 ('episodi.csv.gz',episodes,'fase area regola tipo livello gruppo totali valutabili date iniziali ripristini conStop utili nocivi previsto logNetto mediana primaRipristino deltaCosti deltaCostiRientro costiRientro deltaCostiInizio deltaOrdini'),
 ('attivazioni.csv.gz',eventlog,'area regola tipo lettura azioni valutabili utili logNetto previsto persistenti transitori'),
 ('interazioni.csv',differences,'area regola difese pesi date comeO persiO nuoviO')]:
  save7(pd.DataFrame(rows,columns=labels.split()),name)
if __name__=='__main__':diag()
