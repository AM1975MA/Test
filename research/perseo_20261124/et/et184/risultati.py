"""Risultati sui rendimenti per conto, sulle finestre comuni e sulle taglie del campione."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from comune import *
U=idc('UNICA')
locks=json.loads((O/'scelte.json').read_text())
def stats(a,r,m):
 summaries=[];sens=[];sizes=[];windows=[];ann=[];trans=[];pieces=[];fam=[];diff=[]
 groups={'scelta':np.isin(r,train),'verifica':np.isin(r,valid),'tutti':r>0,'catalogo':r==0}
 for group,idx in groups.items():
  for area in M+(['TUTTI'] if group!='catalogo' else []):
   ii=idx&universe(m,area);nr=ii.sum()
   d=np.ascontiguousarray(a[:,ii]);x=d[:,:,0,0];dd=d[:,:,0,1];log=d[:,:,0,C:]
   delt=x-x[U];loss=dd-dd[U]
   ok=(d[:,:,:,1]-d[U,:,:,1]<=.01000000001).all(axis=2)
   nt=np.sum(np.abs(delt)<=1e-10,axis=1)
   widths={}
   for h in [12,24]:
    w=rolling(log,h)
    f=np.median(w,axis=1)
    widths[h]=f
    if group=='verifica':
     for i,k in enumerate(K):
      for t,v in enumerate(f[i]):windows.append([area,h,k,t+1,v,v-f[U,t],np.median(w[i,:,t]-w[U,:,t])])
    del w
   w1,w2=widths[12],widths[24]
   # Togliere i tre mesi più favorevoli del vantaggio medio come prova di concentrazione.
   z=log-log[U];top=np.argsort(np.mean(z,axis=1),axis=1)[:,-3:]
   for j,k in enumerate(K):
    v=x[j];p=delt[j]
    reduced=np.delete(z[j],top[j],axis=1).sum(axis=1)*12/55
    summaries.append([group,area,k,nr,*np.quantile(v,[.1,.5,.9]),np.mean(v),np.median(dd[j]),np.quantile(dd[j],.9),np.max(dd[j]),
     np.median(v)-np.median(x[U]),np.median(p),int(np.sum(p>1e-10)),nt[j],int(ok[j].sum()),np.median(loss[j]),
     np.median(w1[j]),np.quantile(w1[j],.1),np.sum(w1[j]>w1[U]+1e-10),np.median(w2[j]),np.sum(w2[j]>w2[U]+1e-10),
     np.median(d[j,:,0,2]),np.median(d[j,:,0,3]),np.median(d[j,:,0,5]),np.median(reduced),np.sum(reduced>1e-10),'/'.join(pd.Period('2022-01',freq='M').__add__(int(i)).strftime('%Y-%m') for i in sorted(top[j]))])
    for si,sc in enumerate(SC):
     b=d[j,:,si];ref=d[U,:,si]
     sens.append([group,area,k,sc,nr,np.median(b[:,0]),np.quantile(b[:,1],.9),np.median(b[:,0]-ref[:,0]),np.median(b[:,0])-np.median(ref[:,0]),np.sum(b[:,1]<=ref[:,1]+.01000000001)])
   if group not in ('catalogo',):
    for sz in [40,60,80]:
     sel=(((r[ii]-1)//100)*20+40==sz)
     for j,k in enumerate(K):sizes.append([group,area,sz,k,sel.sum(),np.median(x[j,sel]),np.quantile(dd[j,sel],.9),np.median(delt[j,sel]),np.mean(delt[j,sel]>1e-10)])
   for layer,sub,tag,label,ref,n,sc in s['tests']:
    i=idc(n);j=idc(ref);si=SC.index(sc)
    v=d[i,:,si,0];p=v-x[j];dv=d[i,:,si,1];ww=np.median(rolling(d[i,:,si,C:],12),axis=0)
    changed=np.abs(p)>1e-10
    q=d[i,:,si,C:]-log[j]
    pieces.append([group,area,layer,sub,tag,label,ref,n,sc,nr,np.median(x[j]),np.median(v),np.median(v)-np.median(x[j]),np.median(p),np.sum(p>1e-10),np.sum(~changed),np.sum(p< -1e-10),np.median(p[changed]) if changed.any() else np.nan,
      np.quantile(dv,.9)-np.quantile(dd[j],.9),np.sum(ww>w1[j]+1e-10),np.sum(np.max(abs(q),axis=0)>1e-10),np.sum(np.median(q,axis=0)>1e-10)])
   if group!='verifica':continue
   for start,stop in [(0,12),(12,24),(24,36),(36,48),(48,58),(24,58),(0,24)]:
    result=np.expm1(log[:,:,start:stop].sum(axis=-1));annual=np.expm1(log[:,:,start:stop].sum(axis=-1)/years(m[ii],start,stop))
    for j,k in enumerate(K):
     ann.append([area,2022+start//12,stop-start,k,np.median(result[j]),np.median(annual[j]),np.median(result[j])-np.median(result[U]),np.median(result[j]-result[U]),np.mean(result[j]-result[U]>1e-10)])
    if (start,stop) not in [(24,36),(36,48),(48,58)]:continue
    for origin in ['TUTTI','ESTERI','TR']:
     n=locks[origin+'_'+str(start-2)]
     j=idc(n)
     trans.append([area,2022+start//12,stop-start,origin,n,np.median(result[j]),np.median(result[U]),np.median(result[j])-np.median(result[U]),np.median(result[j]-result[U]),np.mean(result[j]-result[U]>1e-10)])
   # Effetti fattoriali a configurazione costante. Nessuna indipendenza fra le configurazioni.
   fac=pd.DataFrame(s['factorial'],columns='id mappa cluster F7 C tetto shock'.split())
   for key in ['cluster','F7','C','tetto','shock','mappa']:
    cols=[n for n in fac.columns[1:] if n!=key]
    for g,b in fac.groupby(cols):
     pairs=[(0,1)] if key!='mappa' else [('E0000',v) for v in ['E0244','E0344','E0444','E0414']]
     for off,on in pairs:
      h=b.set_index(key).id
      j=idc(h[off]);i=idc(h[on]);tag=key if key!='mappa' else on
      fam.append([area,tag,K[i],K[j],np.median(x[i])-np.median(x[j]),np.median(x[i]-x[j]),np.mean(x[i]>x[j]+1e-10),np.quantile(dd[i],.9)-np.quantile(dd[j],.9),np.sum(w1[i]>w1[j]+1e-10),np.median(w1[i])-np.median(w1[j]),np.median(d[i,:,3,0])-np.median(d[j,:,3,0])])
   for i,j in itertools.combinations(range(24),2):
    p=x[j]-x[i]
    diff.append([area,K[j]+' vs '+K[i],nr,np.median(x[j])-np.median(x[i]),np.median(p),np.sum(p>1e-10),np.sum(abs(p)<=1e-10),np.sum(p< -1e-10),np.quantile(dd[j],.9)-np.quantile(dd[i],.9),np.sum(w1[j]>w1[i]+1e-10)])
  print('sintesi',group,flush=True)
 def put(z,cols,f):
  df=pd.DataFrame(z,columns=cols.split());save(df,f);return df
 u=put(summaries,'fase area modello n p10 med p90 media dd50 dd90 ddMax diffMed medDiff vince pari entro1 medDDdiff stabile p10fin vince12 med24 vince24 ordini stop rotazione logSenza3 vinceSenza3 mesiTolti','risultati.csv.gz')
 save(u[(u.fase=='verifica')&u.modello.isin(P+list(locks.values()))],'modelli.csv')
 save(u[(u.fase=='catalogo')&u.modello.isin(P+list(locks.values()))],'cataloghi.csv')
 put(sens,'fase area modello scenario n med dd90 medDiff diffMed entro1','stress.csv.gz')
 put(sizes,'fase area taglia modello n med dd90 medDiff win','taglie.csv.gz')
 put(windows,'area durata modello inizio med diffMed medDiff','finestre.csv.gz')
 put(ann,'area anno mesi modello medRend medCagr diffMed medDiff win','periodi.csv.gz')
 put(trans,'area anno mesi origine modello medRend medUnica diffMed medDiff win','annuali.csv')
 v=put(pieces,'fase area id gruppo contrasto prova ref modello scenario n medBase medVar diffMed medDiff vince pari perde medCambiati deltaDD vince12 mesiDiversi mesiPositivi','layer.csv.gz')
 save(v[v.fase=='verifica'],'layer_verifica.csv')
 put(diff,'area contrasto n diffMed medDiff vince pari perde deltaDD vince12','appaiati.csv')
 f=put(fam,'area fattore con senza delta medDiff win deltaDD vince12 deltaStabile deltaStress','effetti.csv')
 q=f.assign(positivo=f.delta>1e-10,costo=f.deltaStress>1e-10).groupby(['area','fattore']).agg(n=('con','size'),positivo=('positivo','sum'),med=('delta','median'),minimo=('delta','min'),massimo=('delta','max'),medDD=('deltaDD','median'),medStab=('deltaStabile','median'),medStress=('deltaStress','median'),positivoStress=('costo','sum')).reset_index()
 save(q,'robustezza.csv')
if __name__=='__main__':stats(*openall())
