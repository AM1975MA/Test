"""W26. Identità e peso di ogni proposta prima e dopo l'aggregazione. Confronto marginale a voto ricalcolato."""
from settori import *
from scipy.stats import rankdata
import sys
sys.path.insert(0,'W10')
import ranking
c,d,op,L=load('TR')
n=len(c);s=c.symbol.to_numpy();fam=c.family.to_numpy()
sc=pd.read_csv(Path(__file__).parent/'origini/privato/segnali.csv.gz').query("area=='TR'")
pa=pd.read_csv('D2/et12/dati/piani.csv').query("market=='TR'").set_index('date')
nam=['UNICA','E0013','E0414','S11']
def perf(b,e,j):
 if e>=len(op) or d[e]>pd.Timestamp('2026-11-02'):return np.nan
 return 100*(op[e,j]/op[b,j]-1)
def source(j,row,plan):
 if j not in plan[:2]:return '-'
 if plan[6]:return 'F7'
 tick=c.ticker[j]
 if tick in (row.origin_a,row.origin_b):return 'diretta'
 if fam[j] in fam[c.ticker.isin([row.origin_a,row.origin_b])]:return 'famiglia'
 return 'ripiego'
rows=[];cases=[];preps=[];counts=[];timing=[]
for m in M:
 with np.load(P/'base'/f'FULL_{m}.npz') as u:
  dat=pd.DatetimeIndex(u['dates'])
  for h in u['h'][24:]:
   orig=u['event'][u['event'].searchsorted(h,side='right')-1]
   timing.append([m,dat[h].date(),dat[orig].date(),h-orig])
write(pd.DataFrame(timing,columns='area fotografia piano sedute'.split()),'calendario')
for g in G:
 with np.load(P/'base'/f'{g}_TR.npz') as u:
  a={k:u[k] for k in u}
 days=pd.DatetimeIndex(a['dates']);ix=d.get_indexer(days);hh=a['h']
 f=a['D_base_ord'];keep=a['keep']
 for i,h in enumerate(hh[24:],24):
  mo=str(days[h].to_period('M'));orig=a['event'].searchsorted(h,side='right')-1
  date=str(days[a['event'][orig]].date());row=pa.loc[date];sc0=sc[sc.mese==date[:7]].set_index('ticker')
  assert row.known<date<=str(days[h].date())
  b=ix[h];e=ix[hh[i+1]] if i+1<len(hh) else ix[-1]
  assert days[h]==d[b]
  raw=a['raw'][i];wt=a['w'][:,i];ids=a['ids'][:,i];alpha=a['alpha'][i]
  active=a['D_ids'][h][a['D_w'][h]>0]
  nd=len({tuple(sorted(x)) for x in raw[9:]})
  target={'2026-05':'Corea','2026-08':'Auriferi'}.get(mo,'')
  if target:
   good,_,_=ranking.feature(L[b-127:b]);l=L[b-127:b];rr=np.diff(l,axis=0)
   F=np.column_stack([l[-1]-l[-1-k] for k in (5,21,63,126)]+[np.nanstd(rr[-21:],0),np.nanstd(rr,0),l[-1]-np.nanmax(l[-63:],0),np.nanmean(np.minimum(rr,0)**2,0)**.5,np.nanmean(rr[-63:]>0,0)])
   sel=np.flatnonzero(good&keep)
   X=rankdata(F[sel],axis=0,nan_policy='omit');X=np.nan_to_num((X/np.nanmean(X,0)-1)*np.sqrt(3))
   rank=np.full(n,np.nan);pred=X@a['betas'][i-58,0]
   order=sel[np.argsort(-pred,kind='stable')];rank[order]=1+np.arange(len(sel))
   np.testing.assert_array_equal(order[:2],raw[0])
  for tema in ['Corea','Auriferi']:
   mask=(c.tema.values==tema)&keep
   proposed=np.unique(raw[9:]);proposed=proposed[proposed<n];proposed=proposed[mask[proposed]]
   take=active[mask[active]]
   if len(proposed) or len(take) or tema==target:
    def howmany(v):return int(np.isin(v,np.where(mask)[0]).sum())
    counts.append([g,mo,tema,mask.sum(),len(proposed),len(take),howmany(a['N_ids'][h]),howmany(a['R_ids'][h]),nd,
           *[howmany(a['no_H_'+k][i]) for k in nam],*[howmany(r) for r in raw[9:]]])
   for j in np.union1d(proposed,take):
    votes=((ids==j)*wt).sum(1)*alpha
    final=a['D_w'][h][a['D_ids'][h]==j].sum()
    assert abs(votes.sum())>0 or final==0
    sig=sc0.loc[c.ticker[j]] if c.ticker[j] in sc0.index else None
    rank0=sig['rank'] if sig is not None else np.nan
    sr=source(j,row,a['plan'][orig]);sr2=source(j,row,a['plain'][orig])
    past=f[f['id']==j];owned=past['qty'][past['day']<h].sum()
    buy=past[(past['qty']>0)&(past['day']>=h)&(past['day']<e-ix[0])]
    own0=owned+past['qty'][(past['day']==h)&(past['stop']==0)].sum()
    prev=h-1
    z=[g,mo,tema,s[j],date,row.known,rank0,sr,sr2,nd,int(j in active),final,votes[:9].sum(),*votes[9:],int(j in a['N_ids'][h]),
       *[int(j in a['no_H_'+k][i]) for k in nam],int(owned>0),int(own0>0),int(j in a['D_ids'][prev]),int(j in a['D_ids'][hh[i-1]]),
       int(buy[0]['day'])-h if len(buy) else np.nan,
       *(100*np.expm1(L[b-1,j]-L[b-1-v,j]) for v in [5,21,63,126]),
       *(perf(b,b+v,j) for v in [5,21]),perf(b,e,j),perf(b+1,min(e+1,ix[-1]),j),rank[j] if tema==target else np.nan]
    rows.append(z)
    if tema==target and j in active:
     for k,name in enumerate(nam,9):
      cases.append([g,mo,tema,s[j],name,int(j in raw[k]),float(((ids[k]==j)*wt[k]).sum()),alpha[k],votes[k],int(j not in a['no_H_'+name][i])])
    if tema==target and g=='FULL' and j in active:
     preps.append([mo,tema,s[j],sig.score_date,sig.date,row.known,date,rank0,rank[j],final,*[s[u] for u in raw[0]],s[raw[9,0]],s[raw[9,1]],s[raw[12,0]],s[raw[12,1]]])
a=pd.DataFrame(rows,columns=('g mese tema ticker piano noto rango origine origine_S11 coppie preso peso ridge '+' '.join(nam)+' solo9 '+' '.join('senza_'+k for k in nam)+' gia_posseduto in_portafoglio ieri mese_prima attesa prima5 prima21 prima63 prima126 dopo5 dopo21 dopo_mese ritardo rango_ridge').split())
q=pd.DataFrame(cases,columns='g mese tema ticker percorso proposto peso quota voto perso'.split())
f=pd.DataFrame(counts,columns=('g mese tema presenti proposti presi N R coppie '+' '.join('senza_'+k for k in nam)+' '+' '.join(nam)).split())
write(a,'proposte',P);write(q,'marginali',P);write(f,'tutti',P)
write(pd.DataFrame(preps,columns='mese tema ticker score prima noto entrata rango rango_ridge peso R1 R2 H1 H2 S1 S2'.split()),'interi',P)
a['tipo']=np.where(a.g=='FULL','intero','panieri')
f['tipo']=np.where(f.g=='FULL','intero','panieri')
pick=a[a.preso==1].copy()
x=pick[((pick.mese=='2026-05')&(pick.tema=='Corea'))|((pick.mese=='2026-08')&(pick.tema=='Auriferi'))].copy()
x['via']=np.where(x.origine=='-',x.origine_S11,x.origine)
assert (x[x.tipo=='panieri'].groupby('tema').size().sort_index().values==[26,28]).all()
assert (x.ridge==0).all() and (x.solo9==0).all()
def table(x,keys):
 return x.groupby(keys).agg(posizioni=('g','size'),panieri=('g','nunique'),due_coppie=('coppie',lambda s:(s==2).sum()),rango=('rango','median'),ridge_med=('rango_ridge','median'),
      peso=('peso','mean'),prima5=('prima5','mean'),prima21=('prima21','mean'),prima63=('prima63','mean'),prima126=('prima126','mean'),dopo5=('dopo5','mean'),
      dopo21=('dopo21','mean'),dopo_mese=('dopo_mese','mean'),ritardo=('ritardo','mean'),precedente=('mese_prima','sum'),ieri=('ieri','sum'),detenute=('gia_posseduto','sum'),effettive=('in_portafoglio','sum'),negative=('dopo_mese',lambda s:(s<0).sum())).reset_index()
for label,keys in [('episodi',['tipo','tema']),('origini',['tipo','tema','via']),('linee',['tipo','tema','ticker'])]:
 t=table(x,keys);write(t,label);print(t.round(3).to_string(index=False))
write(table(pick,['tipo','tema','mese']),'precedenti')
q['tipo']=np.where(q.g=='FULL','intero','panieri')
q['attivo']=q.voto>0
q=q.groupby(['tipo','mese','tema','percorso']).agg(n=('g','size'),proposto=('proposto','sum'),attivo=('attivo','sum'),perso=('perso','sum'),voto=('voto','sum'),peso=('peso','mean')).reset_index()
q['quota']=q.voto/q.groupby(['tipo','mese','tema']).voto.transform('sum')
write(q,'percorsi');print(q.round(3).to_string(index=False))
i=f[(f.mese=='2026-05')&(f.tema=='Corea')|(f.mese=='2026-08')&(f.tema=='Auriferi')]
z=i.groupby(['tipo','tema'])[['presenti','proposti','presi','N','R']+['senza_'+k for k in nam]+nam].sum().reset_index()
print(z.to_string(index=False));write(z,'rimozioni')
print(pd.DataFrame(preps))
