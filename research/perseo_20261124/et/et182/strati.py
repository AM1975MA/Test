"""Lettura puntuale dei 15 componenti a parità di calendario, capitale e campione."""
from finish import *
def layers():
 tests=[
 ('Disponibilità','Filtro 120/126 e volume positivo','STRICT','Tenere la soglia d’origine.'),
 ('Famiglie','Senza equivalente | ammettere stessa famiglia','NO_EQ NO_FAMILY','Cercare prima lo strumento equivalente. Evitare i duplicati.'),
 ('Ampiezza','Ripiego sulla probabilità di rialzo estremo','AMPL','Evitare la sostituzione. La calibrazione è un problema separato.'),
 ('Segno','Invertire con probabilità P oltre 50%','P','Conservare il favorito iniziale.'),
 ('Entità','Vantaggio netto V positivo | dimezzare su doppio calo a 63 giorni','V DOWN','Evitare entrambe le variazioni.'),
 ('Incertezza','P e V concordi | P oltre 55% e V positivo','C STRONG','Mantenere C tra le diagnosi. Analizzare TR a parte.'),
 ('Graduatoria','Ripiego su momentum a 63 sedute','MOM','Tenere la graduatoria ORIG filtrata.'),
 ('Rosa','Ripiego senza obbligo di cluster distinto | solo graduatoria | primi due','NO_CLUSTER ORIG TOP2','Conservare la priorità originaria. Rimuovere il vincolo sul solo ripiego.'),
 ('Sostituzioni','Omettere l’ultimo scambio F7','NO_F7','Scarto minimo. La scelta E0244 rinuncia a questo passo per spareggio.'),
 ('Costi','30 punti base per lato','base:cost','La redditività dipende dagli attriti. Mantenere lo stress.'),
 ('Dipendenza','Senza riserva | senza tetto di crisi | senza shock','NO_RESERVE NO_CAP NO_SHOCK','Tenere la riserva. Togliere il tetto nella ricomposizione. Valutare lo shock separatamente.'),
 ('Pesi','50/50 | senza ulteriore concentrazione | solo favorito | F7 senza conferma','PARI NO_MORE SOLO DUE','Usare i quattro stati. La concentrazione incondizionata non risolve.'),
 ('Uscita','Senza Freno | senza TRAIL | TRAIL precedente','NO_BRAKE NO_TRAIL OLD_TRAIL','Tenere Freno e TRAIL corretto.'),
 ('Rientro','Attesa fissa di quattro sedute','WAIT4','Mantenere il rientro adattivo.'),
 ('Esecuzione','Un’apertura di ritardo | costo, ritardo e 10 pb aggiuntivi sugli stop','base:lag base:joint','Nessun vantaggio dal ritardo. Controllare le aperture.')
 ]
 x=pd.read_csv(OUT/'conti.csv.gz');x=x[x.r>0]
 v=[]
 def select(k):return x[(x.name==k.split(':')[0])&(x.scenario==(k.split(':')[1] if ':' in k else 'base'))].set_index(['market','r']).sort_index()
 b=select('base')
 for i,(tag,labels,sets,idea) in enumerate(tests,1):
  for key,lab in zip(sets.split(),labels.split(' | '),strict=True):
   a=select(key);assert a.index.equals(b.index) and len(a)==900
   d=a.cagr-b.cagr;f=a.split=='train'
   diff=lambda mask:a.cagr[mask].median()-b.cagr[mask].median()
   v.append([f'L{i:02}',tag,key,lab,a.cagr.median(),a.cagr.quantile(.1),a.dd.quantile(.90),diff(slice(None)),d.median(),(d>1.e-10).mean(),diff(f),diff(~f),idea])
 write(pd.DataFrame(v,columns='id layer code prova med p10 dd90 diffMedians medDelta win diff630 diff270 lettura'.split()),'layer.csv')
def misc():
 rows=[]
 a=pd.read_csv(W/'balance.csv').query("scope=='P01'")
 tab=a.groupby(['market','pct']).agg(plans=('date','size'),min_size=('min_n','min'),max_size=('max_n','max'),min_pct=('min_pct','min'),max_pct=('max_pct','max'),max_error_pp=('max_abs_pp','max'),min_distinct=('distinct_masks','min')).reset_index()
 write(tab,'bilanciamento.csv')
 for m in M:
  f=pd.read_csv(W/f'families_{m}.csv');ms=np.load(W/f'mask_{m}.npy')
  assert ms.shape==(300,len(f));assert (ms[:100]<=ms[100:200]).all() and (ms[100:200]<=ms[200:]).all()
  for i,s in enumerate([40,60,80]):
   mask=ms[100*i:100*i+100];assert np.all(mask.sum(0)==s)
   for r,q in enumerate(mask):
    rows.append([m,i*100+r+1,s,r+1,int(q.sum()),' '.join(f.ticker[q].astype(str))])
 write(pd.DataFrame(rows,columns='market r pct rep n tickers'.split()),'panieri.csv.gz')
 f=pd.read_csv(OUT/'audit_ordini.csv.gz');assert len(f)==9900
 check=f.groupby(['market','name']).agg(accounts=('total','size'),orders=('period','sum'),from2020=('total','sum'),maxError=('error','max'),minCash=('cash_min','min'),qtyMin=('qty_min','min')).reset_index()
 write(check,'verifica_conti.csv')
 # Gli ISIN comuni nel catalogo non comportano che i due conti detengano i medesimi titoli.
 from bars import metadata
 days=[pd.DatetimeIndex(np.load(OUT/f'nav_{m}.npz')['days']) for m in M]
 idx=days[0].intersection(days[1]).intersection(days[2]);nt=len(idx)
 a,b=[metadata(m)['isin'].dropna() for m in M[1:]]
 common=set(a)&set(b)
 names=['UNICA','E0414+C','MAIN','EXTRA','MAX900']
 def intervals(m,f):
  # Intervalli di possesso dopo gli ordini del giorno, calcolati anche sul saldo d'ingresso.
  t=pd.concat([pd.read_csv(x,usecols=['r','strategy','day','ticker','qty']) for x in sorted((OUT/'ordini').glob(m+'_*.csv.gz'))],ignore_index=True)
  t=t[t.strategy.isin(names)].copy()
  assert t.ticker.isin(f.index).all()
  t['isin']=t.ticker.map(f)
  t=t[t['isin'].isin(common)]
  k=['strategy','r','ticker','isin']
  v=t.groupby(k+['day'],sort=False).qty.sum().reset_index().sort_values(k+['day'])
  v['j']=idx.searchsorted(pd.to_datetime(v.day))
  g=v.groupby(k,sort=False)
  v['k']=g.j.shift(-1).fillna(nt).astype(int);v['pos']=g.qty.cumsum()
  assert v.pos.min()>-1e-6
  v=v[(v.pos>1e-7)&(v.j<v.k)]
  return v[['strategy','r','isin','j','k']]
 ab=intervals('EU',a).merge(intervals('TR',b),on=['strategy','r','isin'])
 ab['start']=np.maximum(ab.j_x,ab.j_y);ab['end']=np.minimum(ab.k_x,ab.k_y)
 ab=ab[ab.start<ab.end]
 res=[]
 for n in names:
  held=np.zeros((300,nt),bool);z=ab[ab.strategy==n]
  for e in z.itertuples():held[e.r-1,e.start:e.end]=True
  res.append([n,len(common),nt,held.size,held.sum(),held.mean(),held.any(1).sum(),z['isin'].nunique()])
 y=pd.DataFrame(res,columns='name ISIN dates daysAll daysOverlap freq nAccounts nISIN'.split())
 write(y,'sovrapposizione.csv');print(y)
if __name__=='__main__':layers();misc()
