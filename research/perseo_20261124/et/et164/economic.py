# Ex-post diagnostic only. Partition ET163 residual on the identical ledger.
import sys,re
sys.path.insert(0,'et163');sys.argv.append('all')
from data163 import *
cat=pd.read_csv('inspect/inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin')
euro=pd.read_csv('inspect/inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz').query("market=='EU'").set_index('ticker')
def subtype(m,t,tag):
 if tag=='-':return '-'
 if m=='EU':return str(euro.loc[t,'gruppo'])
 if m=='USA':
  for k,ls in dict(banks='KRE KBE',semis='XSD',gold='IAU GLD',platinum='PALL PPLT',wti='USO USL DBO',retail='XRT').items():
   if t in ls.split():return k
  return '-'
 s=str(cat.loc[t,'broker_name'])+' '+str(cat.loc[t,'index'])
 for k,v in dict(semis='semiconductor',gold='gold',silver='silver',copper='copper',cyber='cyber|digital security',cloud='cloud',ai='artificial intelligence|ai & big data',solar='solar',hydrogen='hydrogen',banks='banks',biotech='biotech',china_tech='china tech|hang seng tech',autos='automobile').items():
  if re.search(v,s,re.I):return k
 return '-'
def run(m):
 d,O,g,fam,W,fee,stop,ret,err=data(m)
 X=O.pct_change(fill_method=None)
 tags=pd.read_csv('et163/retro/tags_'+m+'.csv').set_index('ticker').tag
 sub=pd.Series({t:subtype(m,t,tags[t]) for t in tags.index})
 legs=pd.read_csv('et163/retro/legs_'+m+'.csv')
 dates=sorted(g.date.unique());out=[]
 for j,dt in enumerate(dates):
  ids=pd.Index(g[g.date==dt].ticker);family=fam.loc[dt].reindex(ids).to_numpy()
  h=X.index<pd.Timestamp(dt);A=X.loc[h,ids].to_numpy()
  i=d.index.get_loc(dt);end=d.index.get_loc(dates[j+1]) if j<57 else len(d)-1
  R=ret.iloc[i:end][ids].to_numpy();net=d.nav.pct_change().values[i+1:end+1]
  scale=100*np.log1p(net)/np.where(net==0,1,net)/4.829667960327727
  for l in legs[legs.plan==dt].itertuples():
   k=ids.get_loc(l.ticker);tag=tags[l.ticker];label=sub[l.ticker]
   outrow=dict(plan=dt,ticker=l.ticker,sector=tag,sub=label,exposure=l.days,matched=0.,n=0,common=l.common,subfactor=0.,individual=0.,unresolved=l.specific,unknown=l.unknown)
   out.append(outrow)
   if label=='-' or tag=='-' or l.covered==0:continue
   other=family!=family[k];M=np.nanmean(A[:,other],1)
   ok=np.isfinite(A[:,k])&np.isfinite(M)
   S=other&(tags.loc[ids].values==tag)&((np.isfinite(A)&ok[:,None]).sum(0)>=60)
   assert S.sum()==l.catalog_n
   sel=np.where(S&(sub.loc[ids].values==label))[0]
   sel=sel[np.unique(family[sel],return_index=True)[1]]
   outrow['n']=len(sel)
   if len(sel)<2 or not (S&(sub.loc[ids].values!=label)).any():continue
   B=np.nanmean(A[:,S],1);T=np.nanmean(A[:,sel],1)
   ix=ok&(np.isfinite(A[:,S]).sum(1)>=2)&(np.isfinite(A[:,sel]).sum(1)>=2)
   if ix.sum()<60:continue
   Z=np.column_stack([np.ones(ix.sum()),M[ix],B[ix]])
   coeff=np.linalg.lstsq(Z,T[ix],rcond=None)[0]
   e=T[ix]-Z@coeff
   if e@e<1.e-10:continue
   beta=e@A[ix,k]/(e@e)
   # Reconstruct the frozen market and broad sector contributions from ET163.
   fit=ok&(np.isfinite(A[:,S]).sum(1)>=2)
   G=np.column_stack([np.ones(fit.sum()),M[fit],B[fit]])
   bg=np.linalg.lstsq(G,A[fit,k],rcond=None)[0][-1];gm=np.linalg.lstsq(G[:,:2],B[fit],rcond=None)[0][1]
   mf=np.nanmean(R[:,other],1);bf=np.nanmean(R[:,S],1);tf=np.nanmean(R[:,sel],1)
   known=np.isfinite(R[:,S]).sum(1)>=2
   cover=(np.isfinite(R[:,sel]).sum(1)>=2)&known
   wt=W[l.ticker].values[i:end]
   broad=bg*(bf-gm*mf)
   assert abs(np.nansum(scale*wt*known*broad)-l.common)<1e-6
   gain=beta*(tf-coeff[1]*mf-coeff[2]*bf)
   common=np.nansum(wt*scale*cover*gain)
   residual=np.nansum(wt*scale*cover*(R[:,k]-l.beta*mf-broad))
   outrow.update(matched=wt[cover].sum(),subfactor=common,individual=residual-common,unresolved=l.specific-residual)
 a=pd.DataFrame(out)
 assert abs((a.subfactor+a.individual+a.unresolved).sum()-legs.specific.sum())<1.e-7
 a.to_csv('et164/retro_'+m+'.csv',index=False)
 print(m,a[['matched','subfactor','individual','unresolved']].sum(),a.matched.sum()/pd.read_csv('et163/retro/daily_'+m+'.csv').weight.sum())
for m in ['USA','EU','TR']:run(m)
