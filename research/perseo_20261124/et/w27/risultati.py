"""Confronti appaiati. I panieri dello stesso mese non costituiscono repliche temporali."""
from pannello import *
from math import comb
from itertools import permutations
S='MFAC'
B='area insieme orizzonte'.split()
Z=B+['mese'];J=Z+['g']
def read(n):
 return pd.read_csv(P/(n+'.csv.gz'),float_precision='round_trip')
def scala(a):
 a=a.copy();a['insieme']=np.where(a.g.eq('FULL'),'intero','panieri');return a
def aggregate(a,metrics):
 return a.groupby(J)[metrics].mean().groupby(level=Z).mean().reset_index()
def ratios(q):
 x={}
 for i in ('0','15','freq'):
  tp,fp,tn,fn=[q[k+i] for k in ('tp','fp','tn','fn')]
  def div(a,b):return a/b if b else np.nan
  x['bal'+i]=.5*(div(tp,tp+fn)+div(tn,tn+fp))
  x['prec'+i]=div(tp,tp+fp)
  x['rimbalzi_persi'+i]=div(fn,tp+fn)
  x['falsi_positivi'+i]=div(fp,tn+fp)
  x['acc'+i]=tp+tn
 return x
def calc(a):
 a=a.copy()
 a['r']=np.where(a.orizzonte=='mese',a.y,a.y5)
 a=a[a.r.notna()].copy()
 a['ypos']=(a.r>0).astype(int);y=a.ypos
 metrics=['r','ypos']
 for i in list(range(16))+['freq']:
  p=a['p'+str(i)] if i!='freq' else a.freq
  k='b'+str(i);a[k]=(p-y)**2;metrics.append(k)
  if i not in (0,15,'freq'):continue
  for v,c in [('tp',(p>=.5)&(y==1)),('fp',(p>=.5)&(y==0)),('tn',(p<.5)&(y==0)),('fn',(p<.5)&(y==1))]:
   a[v+str(i)]=c.astype(int);metrics.append(v+str(i))
 a['delta']=a.b0-a.b15;a['vsfreq']=a.bfreq-a.b15
 a['cambi']=((a.p15>=.5)!=(a.p0>=.5)).astype(int)
 a['corretti']=a.cambi*(a.tp15+a.tn15);a['peggiorati']=a.cambi-a.corretti
 metrics+=['delta','vsfreq','cambi','corretti','peggiorati']
 for j,k in enumerate(S):
  b=1<<j
  a['add'+k]=a.b0-a['b'+str(b)]
  a['drop'+k]=a['b'+str(15-b)]-a.b15
  a['sh'+k]=sum((a['b'+str(l)]-a['b'+str(l+b)])/(4*comb(3,l.bit_count())) for l in range(16) if not l&b)
  metrics+=['add'+k,'drop'+k,'sh'+k]
 np.testing.assert_allclose(a[['sh'+k for k in S]].sum(axis=1),a.delta,atol=1e-14)
 # AUC entro paniere e mese con entrambe le classi. Pari merito vale mezzo punto.
 gp=a.groupby(J,sort=False)
 n=gp.ypos.transform('size');up=gp.ypos.transform('sum');down=n-up
 for q in ['0','15']:
  score=gp['p'+q].rank(method='average')*y
  a['auc'+q]=(n*score-up*(up+1)/2)/(up*down).replace(0,np.nan)
  metrics+=['auc'+q]
 a['pair']=up*down>0
 return a,metrics
def periods(q):
 for label,mask in [('totale',q.mese!=''),('pre26',q.mese<'2026'),('2024',q.mese.str.startswith('2024')),('2025',q.mese.str.startswith('2025')),('2026',q.mese.str.startswith('2026'))]:
  yield label,q[mask]
def summaries(a,metrics):
 w=aggregate(a,metrics)
 save(w,'mesi')
 rows=[];sens=[];raw=[];baskets=[];lams=[]
 for key,q in a.groupby(B):
  m=w[(w[B]==key).all(axis=1)]
  for label,h in periods(m):
   r=q[q.mese.isin(h.mese)]
   avg=h[metrics].mean()
   rows.append(dict(zip(B,key))|dict(periodo=label,mesi=len(h),osservazioni=len(r),positivi=int(r.ypos.sum()),vittorie=int((h.delta>0).sum()),mesi_auc=h.auc15.count(),gruppi_auc=r[r.pair].groupby(['g','mese']).ngroups)|avg.to_dict()|ratios(avg))
  for model in ['0','15','freq']:
   raw.append([*key,model,len(q),*[q[i+model].sum() for i in ('tp','fp','tn','fn')],q.cambi.sum(),q.corretti.sum(),q.peggiorati.sum()])
  for g,r in q.groupby('g'):
   h=r.groupby('mese')[metrics].mean().mean()
   baskets.append([*key,g,r.mese.nunique(),len(r),h.delta,h.vsfreq,h.b0,h.b15,*[h['sh'+k] for k in S]])
  for t in range(16):
   ct=q['l'+str(t)].value_counts()
   lams.append([*key,t,*[ct.get(k,0) for k in (1.,.1,.01)]])
  best=m.loc[m.delta.idxmax(),'mese']
  for lab,r in [('senza_migliore',q[q.mese!=best]),('C_completo',q[q.nc==3]),('C_parziale_o_assente',q[q.nc<3]),('tutte_famiglie',q[np.where(q.orizzonte=='mese',q.ny,q.ny5)==q.nf]),('H',q[q.H==1]),('senza_H',q[q.H==0])]:
   h=aggregate(r,metrics)
   sens.append([*key,lab,best if lab=='senza_migliore' else '',len(r),len(h),*h[['delta','vsfreq','shM','shF','shA','shC','ypos','r']].mean()])
 u=pd.DataFrame(rows)
 save(u,'sintesi')
 save(pd.DataFrame(raw,columns=B+'modello casi veri_rimbalzi falsi_rimbalzi veri_non_recuperi rimbalzi_persi discordi_15_0 corretti_15 errori_15'.split()),'classi')
 save(pd.DataFrame(sens,columns=B+'controllo mese_tolto casi mesi delta vsfreq shM shF shA shC quota_pos rendimento'.split()),'sensibilita')
 save(pd.DataFrame(baskets,columns=B+'g mesi casi delta vsfreq b0 b15 shM shF shA shC'.split()),'gruppi')
 save(pd.DataFrame(lams,columns=B+'modello l1 l01 l001'.split()),'penali')
 return w,u
def transitions():
 d=scala(read('pannello'))
 d=d[(d.m21<0)&(d.t>=24)&d.y.notna()&d.y5.notna()].copy()
 d['orizzonte']='entrambi'
 cl=['precoce_confermato','effimero','tardivo','nessuno']
 d['tipo']=np.select([(d.y5>0)&(d.y>0),(d.y5>0)&(d.y<=0),(d.y5<=0)&(d.y>0)],cl[:3],default=cl[3])
 for k in cl:d[k]=d.tipo.eq(k).astype(int)
 rows=[]
 for key,q in d.groupby(['area','insieme']):
  for label,h in periods(q):
   p=aggregate(h,cl).loc[:,cl].mean()
   rows.append([*key,label,len(h),h.mese.nunique(),*h[cl].sum(),*p,p.effimero/(p.effimero+p.precoce_confermato),p.tardivo/(p.tardivo+p.nessuno)])
 save(pd.DataFrame(rows,columns=['area','insieme','periodo','n','mesi']+['n_'+k for k in cl]+cl+['quota_svaniti_su_positivi5','quota_tardivi_su_negativi5']),'transizioni')
def storico(a):
 # Riscontro indipendente del differenziale di W26C e del segno per settori proposti.
 d=scala(read('pannello').merge(read('storico'),on=K,validate='1:1'))
 d=d[(d.t>=24)&(d.m21<0)].copy();d['orizzonte']='mese';d['positivo']=(d.y>0).astype(int)
 both=d.groupby(J+['H'])[['y','positivo']].mean().unstack()
 q=pd.DataFrame({k+str(j):both[k,j] for k in ('y','positivo') for j in (0,1)}).dropna().groupby(level=Z).mean().reset_index()
 q['vantaggio']=q.y1-q.y0;q['dsegno']=q.positivo1-q.positivo0
 save(q,'storico_mesi')
 rows=[]
 for key,v in q.groupby(B):
  for lab,u in periods(v):
   rows.append([*key,lab,len(u),(u.vantaggio>0).sum(),*u[['vantaggio','positivo1','positivo0','dsegno']].mean()])
 save(pd.DataFrame(rows,columns=B+['periodo','mesi','vinti','punti','pos_H','pos_altri','dsegno']),'storico')
def bands(w,keys=('delta','vsfreq','shM','shF','shA','shC'),suffix=''):
 # Nessuna data mancante viene convertita in un esito zero.
 rng=np.random.default_rng(20261228)
 pick=((rng.integers(0,34,size=(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
 rep=np.stack([np.bincount(h,minlength=34) for h in pick])
 dates=pd.period_range('2024-01','2026-10',freq='M').astype(str)
 memory=[];sims=[]
 for (area,hr),q in w[w.insieme=='panieri'].groupby(['area','orizzonte']):
  q=q.set_index('mese').reindex(dates)
  for k in keys:
   x=q[k].values
   memory.append([area,hr,k,np.isfinite(x).sum(),np.nanmean(x),np.nanmean(x[:24])])
   count=rep@np.isfinite(x)
   sims.append((rep@np.nan_to_num(x))/np.where(count>0,count,np.nan))
 sims=np.array(sims);ok=np.isfinite(sims).all(0)
 assert ok.sum()>=9900 and len(memory)==len(keys)*6
 u=pd.DataFrame(memory,columns=['area','orizzonte','misura','mesi','stima','pre26'])
 sd=sims[:,ok].std(axis=1,ddof=1);assert (sd>0).all()
 z=(sims[:,ok]-u.stima.to_numpy()[:,None])/sd[:,None]
 mx=np.max(abs(z),axis=0);crit=np.quantile(mx,.95)
 u['se']=sd;u['crit']=crit;u['repliche']=ok.sum();u['inf']=u.stima-crit*sd;u['sup']=u.stima+crit*sd
 save(u,'intervalli'+suffix)
 print(u[['area','orizzonte','misura','mesi','stima','pre26','inf','sup']].round(5).to_string(index=False))
if __name__=='__main__':
 a=scala(read('stime').merge(read('storico'),on=K,validate='m:1'))
 assert len(a)==22573
 transitions();storico(a)
 a,metrics=calc(a);w,u=summaries(a,metrics);bands(w)
 print(u[u.periodo=='totale'][B+'mesi osservazioni b0 b15 bfreq ypos bal0 bal15 auc0 auc15'.split()].round(4).to_string(index=False))
