from analisi import np,pd,B,s,A,M,L,sim,results,check,data
import analisi as a
from itertools import combinations
a.setup('TR');rows=[];joint=[];op=[];nav={};tr=[];sums=[]
for sc in ['base','stress1','stress2','estremo','consuntivo']:
 h=pd.read_csv(B/'TR_conti.csv').query('scenario==@sc').set_index('modello')
 if sc in ('base','stress1','stress2'):
  for fam,ev,ref in [('rev',list(a.rev),M),('sost',[k for k,j in a.subs],'noSub')]:
   df=pd.read_csv(B/f'coalizioni_{fam}_{sc}.csv').set_index('mask')
   assert abs(df.CAGR.iloc[0]-h.loc[ref].CAGR)<1e-12
   for n in (1,2,3):
    subs=[]
    for comb in combinations(sorted(set(ev)),n):
     b=sum(1<<j for j,k in enumerate(ev) if k not in comb)
     rr=df.loc[b]
     d=rr.CAGR-h.loc[ref].CAGR
     rows.append([fam,sc,n,'|'.join(map(data,comb)),b,rr.CAGR,d,rr.Sharpe-h.loc[ref].Sharpe])
     subs.append(d)
    sums.append([fam,sc,n,len(subs),sum(v>1.e-12 for v in subs),min(subs),np.median(subs),max(subs)])
 for n in (2,3):
  dates=[s.d.get_loc(d) for d in ['2024-01-04','2024-06-05'][:n-1]]
  z=a.drop('revL',dates)
  keys=[u for u in a.subs if data(u[0])=='2024-09-11'];assert len(keys)==2
  for k,j in keys:
   end=a.subs[k,j][0]
   z[0][k:end,j]=a.g[A][0][k:end,j]
  v,f,*extra=sim(z,s.a,s.b,sc)
  nav[f'{sc}_{n}']=v;tr.extend((sc,n,*o) for o in f)
  joint.append(dict(scenario=sc,n=n,**results(v),**extra[-1],errore=check(v,f),vs_mensile=results(v)['CAGR']-h.loc[M].CAGR))
 v,f,*_=sim(a.g[L],s.a,s.b,sc)
 j=s.tk.get_loc('IE00BJ5JPG56')
 t=[r for r in f if r[1]==j and '2024-09-11'<=data(r[0])<='2024-10-10']
 assert sum(r[2] for r in t)==0
 op.append([sc,s.tk[j],data(t[0][0]),data(t[-1][0]),sum(max(0,r[2]) for r in t),-sum(r[2]*r[3]+r[4] for r in t),max(abs(r[2])/s.vol[r[0],j] for r in t)])
for label,vals,cols in [('combinazioni',rows,'famiglia scenario n date mask CAGR delta delta_Sharpe'),('distribuzione',sums,'famiglia scenario n totale positivi minimo mediana massimo'),('episodio',op,'scenario ISIN inizio fine quote pnl_netto max_frazione_volume')]:
 pd.DataFrame(vals,columns=cols.split()).to_csv(B/(label+'.csv'),index=False)
pd.DataFrame(joint).to_csv(B/'congiunta.csv',index=False)
np.savez_compressed(B/'extra_nav.npz',**nav)
pd.DataFrame(tr,columns='scenario n k j delta prezzo costo tipo'.split()).to_csv(B/'extra_ordini.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
