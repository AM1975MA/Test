from utility import *
import sys
sys.path.insert(0,'p14')
from fit import weights,fit,calibrate,Mcols,Rcols,P
def reconstruct(area,z):
 # Replay P14 rolling regression for h20, recompute threshold on its original errors.
 m=pd.read_csv('p14/'+area+'_market.csv.gz');d=pd.read_csv('p14/'+area+'_samples.csv.gz')
 m=m[m['index']=='all'].reset_index(drop=True);d=d[d['index']=='all'].reset_index(drop=True)
 mt=m.t.values;t=d.t.values;mi=np.searchsorted(mt,t);months=m.date.str[:7].values
 Y=d.Y20.values;M=m.M20.values;R=Y-M[mi]
 FM=np.full((len(m),5),np.nan);FR=np.full((len(d),5),np.nan)
 out=[]
 for mo in np.unique(months[months>='2022-01']):
  u=months==mo;v=u[mi];cut=mt[u].min();indices=[]
  for X,y,tt,test,s in [(m[Mcols].values,M,mt,u,FM),(d[Rcols].values,R,t,v,FR)]:
   tr=np.isfinite(y)&(tt+20<cut);s[test]=fit(X[tr],y[tr],weights(tt[tr]),X[test])
   if mo>='2024-01':
    a=tr&np.isfinite(s[:,0]);indices.append(np.argmin(weights(tt[a])@((s[a,:4]-y[a,None])**2)))
  if mo<'2024-01':continue
  j,k=indices;f=FM[mi,j]+FR[:,k];valid=np.isfinite(f)&np.isfinite(Y)&(Y!=0)&(t+20<cut)
  wt=weights(t[valid]);e=Y[valid]-f[valid];order=np.argsort(e)
  threshold=-e[order][np.searchsorted(np.cumsum(wt[order]),.5,side='right')]
  rec=d.loc[v,['date','t','cluster']].copy();rec['cutoff']=threshold
  for name,est in [('full',f),('fixM',FM[mi,4]+FR[:,k]),('fixR',FM[mi,j]+FR[:,4]),('fixBoth',FM[mi,4]+FR[:,4])]:
   rec[name]=calibrate(Y[valid],f[valid],wt,est[v])
   assert np.array_equal(rec[name]<.5,est[v]<=threshold)
  out.append(rec)
 a=z.merge(pd.concat(out),on=['date','t','cluster'],validate='one_to_one')
 assert len(a)==len(z)
 np.testing.assert_allclose(a.pS,a.full,atol=1e-10,rtol=0)
 return a
def tranche(a,scope,offset):
 # score both horizons on the same members. Positive values favour the signal.
 b=a[np.isfinite(a[offset])&np.isfinite(a.start)&np.isfinite(a.whole)].copy()
 b['confirmed']=b.start>0;b['good']=b[offset]>0;b['original']=b.whole>0
 for sample,g in [('all',b),('2025+',b[b.date>='2025'])]:
  base=dict(area=m,scope=scope,entry=offset,sample=sample)
  for state,j in g.groupby('confirmed'):
   delayed.append(dict(**base,confirmed=state,n=len(j),dates=j.date.nunique(),success=j.good.sum(),rate=j.good.mean(),original=j.original.mean(),mean=j[offset].mean(),eqdate=j.groupby('date').good.mean().mean(),mean_date=j.groupby('date')[offset].mean().mean(),old_false=sum(j.false==1),old_real=sum(j.false==0)))
  for field in ['original','good',offset]:
   for same in ([False,True] if 'S' in scope else [False]):
    k=['date']+(['S'] if same else [])
    g0=g.groupby(k+['confirmed'])[field].mean().unstack().reindex(columns=[False,True]);diff=(g0[True]-g0[False]).groupby(level=0).mean()
    dbands.append(dict(**base,metric=field,same=same,**interval(diff,'2024-01' if sample=='all' else '2025-01')))
delayed=[];dbands=[];ablate=[];signatures=[]
for m in areas:
 a=pd.read_pickle('private/'+m+'S.pkl');a=a[a.fire].copy();q=get('privP/'+m+'_data.npz')
 i=a.id.values;d=a.t.values;S=a.S.values
 ok=(q['v'][d[:,None]+np.arange(5),i[:,None]]>0).all(1)
 a['start']=np.where(ok,a.early,np.nan);a['whole']=S*a.Y
 np.testing.assert_allclose(a.start,np.where(ok,S*(q['c'][d+4,i]/q['o'][d,i]-1),np.nan),atol=1.e-12,equal_nan=True)
 for lab,p in [('c5',q['c'][d+4,i]),('o6',q['o'][d+5,i])]:
  a[lab]=np.where(np.isfinite(a.Y),S*(q['c'][d+19,i]/p-1),np.nan)
  tranche(a[a.pairA],'S_A2',lab);tranche(a,'S_catalog',lab)
 z=reconstruct(m,pd.read_pickle('private/'+m+'H20.pkl'))
 z5=pd.read_pickle('private/'+m+'H5.pkl')
 z=z.merge(z5[['date','cluster','Y']].rename(columns={'Y':'y5'}),on=['date','cluster'],validate='one_to_one')
 z['start']=-z.y5;z['whole']=-z.Y;z['c5']=z.y5-z.Y
 tranche(z[z.fire],'H20','c5')
 for scope,take in [('all',z.fire),('new',z.fire&~z.direct),('both',z.fire&z.direct)]:
  v=z[take&(z.Y!=0)&z.Y.notna()].copy()
  for period,g in [('all',v),('2025+',v[v.date>='2025'])]:
   for name,h in [('negative',g.fS<0),('fixM',g.fixM<.5),('fixR',g.fixR<.5),('fixBoth',g.fixBoth<.5),('onlyMcritical',(g.fixM>=.5)&(g.fixR<.5)),('onlyRcritical',(g.fixR>=.5)&(g.fixM<.5)),('bothCritical',(g.fixM>=.5)&(g.fixR>=.5)),('neitherCritical',(g.fixM<.5)&(g.fixR<.5))]:
    t=g[h];ablate.append(dict(area=m,group=scope,period=period,condition=name,n=len(g),retained=len(t),false=sum(t.Y>0),real=sum(t.Y<0),dropped_false=sum(g.Y>0)-sum(t.Y>0),dropped_real=sum(g.Y<0)-sum(t.Y<0)))
  for lab,h in [('false',v.Y>0),('real',v.Y<0)]:
   t=v[h];signatures.append(dict(area=m,group=scope,kind=lab,n=len(t),market_up=sum(t.M>0),market_down=sum(t.M<0),market_positive_relative_negative=sum((t.M>0)&(t.R<0)),p_min=t.pS.min(),p_median=t.pS.median(),p_max=t.pS.max(),cutoff=t.cutoff.median(),forecast=t.fS.median(),realized=t.Y.median()))
 write(z[z.fire][['date','cluster','pS','fS','cutoff','fixM','fixR','fixBoth','start','c5','Y','M','R']],'private/'+m+'_mechanism')
for k,data in [('delay',delayed),('delay_bands',dbands),('ablation',ablate),('signatures',signatures)]:write(data,'p15/'+k)
print('Calibration replicated')
