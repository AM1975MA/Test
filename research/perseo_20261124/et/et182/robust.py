"""Stabilità dei vantaggi al variare delle date, dei ticker e delle aree."""
from finish import *
from bars import metadata
from collections import Counter
Y=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
def data():
 x=pd.read_csv(OUT/'mesi.csv.gz');d=pd.read_csv(OUT/'conti.csv.gz')
 x=x[(x.scenario=='base')&(x.r>0)];d=d[(d.scenario=='base')&(d.r>0)]
 return d.merge(x,on=['r','name','market','scenario'],validate='1:1')
def bootstrap(d,secondary=False):
 rng=np.random.default_rng(20261221)
 diffs=[(n,'UNICA') for n in ['MAIN','EXTRA','MAX900','E0414','E0013','E14']]+[('E0414+C','E0414'),('E14+C','E14'),('C','base'),('MAIN','base'),('M_C','MAIN')]
 if secondary:
  u=pd.read_csv(OUT/'post_conti.csv.gz');v=pd.read_csv(OUT/'pareggio.csv.gz')
  d=pd.concat([d,u[u.scenario=='base'],v[v.scenario=='base']],ignore_index=True)
  diffs=[('POST','UNICA'),('POST','EXTRA'),('POST','MAIN'),('EXTRA','MAIN'),('EXTRA','E0244_F7'),('M_no_shock','MAIN'),('MAIN','M_cap'),('MAIN','M_cluster'),('E0013+C','E0013'),('EXTRA','E0414'),('M_no_shock','UNICA')]
 tables={n:d[d.name==n].sort_values(['market','r'])[MONTH].values for n in set(sum(([n,b] for n,b in diffs),[]))}
 out=[]
 for length in (6,3,12):
  count=12000
  seq=(rng.integers(0,58,(count,(58+length-1)//length,1))+np.arange(length))%58
  seq=seq.reshape(count,-1)[:,:58]
  ks=np.vstack([np.bincount(v,minlength=58) for v in seq])
  original=np.array([np.median(np.expm1(tables[a].sum(1)/Y)-np.expm1(tables[b].sum(1)/Y)) for a,b in diffs])
  def sim(K):
   proj={n:np.expm1(K@v.T/Y) for n,v in tables.items()}
   return np.array([np.median(proj[a]-proj[b],axis=1) for a,b in diffs]).T
  result=np.vstack([sim(k) for k in np.array_split(ks,30)])
  sd=result.std(0,ddof=1);alpha=np.quantile(np.max(np.abs((result-original)/np.where(sd>1.e-14,sd,np.inf)),axis=1),.95)
  for j,(a,b) in enumerate(diffs):
   v=tables[a]-tables[b];omit=np.sort(v,axis=1)[:,:-3].sum(1)*58/55/Y
   out.append([a,b,length,count,original[j],*np.percentile(result[:,j],[2.5,97.5]),original[j]-alpha*sd[j],original[j]+alpha*sd[j],np.median(omit),np.mean(omit>1e-10)])
 write(pd.DataFrame(out,columns='strategy vs block n medDelta p025 p975 lowerSim upperSim medianTrimLogPa winTrim'.split()),'blocchi_post.csv' if secondary else 'blocchi.csv')
def ticks(d):
 out=[];extra=[];over=[]
 for m in M:
  f=pd.read_csv(W/f'families_{m}.csv');ms=np.load(W/f'mask_{m}.npy')
  for name in ['UNICA','E14','E0013','E0414','E0414+C','MAIN','EXTRA','MAX900','M_C']:
   g=d[(d.market==m)&(d.name==name)].sort_values('r')
   a=g.cagr.values
   for size in (0,1,2):
    mask=ms[size*100:size*100+100]
    r=a[size*100:size*100+100]
    v=np.percentile(np.where(mask,r[:,None],np.nan),50,axis=0) if False else np.nanmedian(np.where(mask,r[:,None],np.nan),axis=0)
    u=np.nanmedian(np.where(mask,np.nan,r[:,None]),axis=0)
    out.extend(zip([m]*len(v),[name]*len(v),[40+size*20]*len(v),f.ticker,f.family,v,u,v-u))
  if m=='USA':
   i,j=f.index[f.ticker.isin(['VTI','UNG'])]
   for name,ctrl in [('E0414+C','E0414'),('E14+C','E14'),('M_C','MAIN')]:
    a,b=[d[(d.market==m)&(d.name==n)].sort_values('r').cagr.values for n in (name,ctrl)]
    for s in [40,60,80,0]:
     level=np.arange(300)//100*20+40
     for tag,X in [('both',ms[:,i]&ms[:,j]),('one',ms[:,i]^ms[:,j]),('none',~(ms[:,i]|ms[:,j]))]:
      ix=X&((level==s)|(s==0));v=a[ix]-b[ix]
      if len(v):extra.append([name,ctrl,s,tag,len(v),np.median(v),np.mean(v),np.mean(v>1e-10),np.mean(abs(v)<=1e-10),np.mean(v< -1e-10)])
  ma=metadata(m)
  print(m,'isin',ma['isin'].notna().sum())
  over.append((m,set(ma['isin'].dropna()),set(ma.family.dropna())))
 o=pd.DataFrame(out,columns='market strategy pct ticker family present absent delta'.split())
 write(o,'influenza_ticker.csv.gz')
 s=o.groupby(['market','strategy','ticker']).delta.mean().reset_index()
 write(s.loc[s.groupby(['market','strategy']).delta.idxmax()],'maggiori_dipendenze.csv')
 write(pd.DataFrame(extra,columns='strategy vs pct VTI_UNG n medDelta meanDelta win tie loss'.split()),'episodio_USA.csv')
 overlaps=[]
 for (m,f,u),(n,g,v) in itertools.combinations(over,2):
  overlaps.append([m,n,len(f),len(g),len(f&g),len(u&v)])
 write(pd.DataFrame(overlaps,columns='left right knownISIN1 knownISIN2 commonISIN commonFamilyLabel'.split()),'duplicati.csv')
def mix(d):
 # Combinazione di tre indici di conto con calendario mensile comune. Confronti alle sole date di piano.
 rows=[];co=[];raw=[]
 for name in [*STRAT,'MAIN','EXTRA','base','MAX900']:
  a=np.array([np.exp(d[(d.name==name)&(d.market==m)].sort_values('r')[MONTH].values) for m in M])
  for i,j in [(0,1),(1,2),(0,2)]:
   x=a[i]-a[i].mean(1,keepdims=True);y=a[j]-a[j].mean(1,keepdims=True)
   corr=(x*y).sum(1)/np.sqrt((x*x).sum(1)*(y*y).sum(1))
   co.append([name,M[i],M[j],*np.percentile(corr,[10,50,90])])
  for tag,group in [('USA',[0]),('EU',[1]),('TR',[2]),('EU+TR',[1,2]),('USA+EU',[0,1]),('USA+TR',[0,2]),('MIX',[0,1,2])]:
   for fx in ([0,-.10,.10] if tag=='MIX' else [0]):
    p=a[group].copy()
    if fx:p[0]*=(1+fx)**(Y/58)
    q=p.mean(0)
    churn=np.abs(p/p.sum(0,keepdims=True)-1/len(group)).sum(0)
    churn[:,-1]=0.
    # Per il misto, sensibilità addizionale di 30 pb sul turnover tra sottoconti.
    for cost in ([0,.003] if tag=='MIX' and fx==0 else [0]):
     nav=np.column_stack([np.ones(len(q)),(q*(1-churn*cost)).cumprod(1)])
     r=nav[:,-1]**(1/Y)-1;dd=1.-(nav/np.maximum.accumulate(nav,axis=1)).min(1)
     vol=np.log(q).std(1,ddof=1)*np.sqrt(12)
     rows.append([name,tag,fx,cost,*np.percentile(r,[10,50,90]),*np.percentile(dd,[50,90]),np.median(vol),np.median(churn.sum(1)/Y)])
     raw.extend(zip([name]*300,[tag]*300,[fx]*300,[cost]*300,range(1,301),r,dd,vol))
 write(pd.DataFrame(rows,columns='strategy group usd_change turnover_cost p10 med p90 dd50_month dd90_month vol med_churn'.split()),'misti.csv')
 write(pd.DataFrame(raw,columns='strategy group usd_change turnover_cost r cagr dd_month vol'.split()),'misti_dettaglio.csv.gz')
 write(pd.DataFrame(co,columns='name a b p10 med p90'.split()),'correlazioni.csv')
if __name__=='__main__':
 d=data()
 if 'post' in sys.argv:bootstrap(d,True)
 else:mix(d);ticks(d);bootstrap(d)
