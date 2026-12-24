from fit import *
from scipy.linalg import solve
from math import ceil
# Second implementation of the forecast through normal equations. Additional exploratory controls.
data=read(w/'details.csv.gz')
audit=read(w/'audit.csv.gz')
assert (audit['last']<audit.cut).all() and (audit.lastval.dropna()<audit.loc[audit.lastval.notna(),'cut']).all()
assert (audit[audit.month>='2024'].groupby(['area','ix','model']).size()==34).all()
extra={'unconditionalR':base+['shock','dd'],'lossGatedR':base+['lossShock','lossDD'],'simple': ['m5'],'shock':base+['Lshock'],'dd':base+['Ldd'],'flag':base+['weak'],'negative5':base+['neg5'],'WEDflag':mods['WED']+['weak'],'WRflag':mods['WR']+['weak'],'WREDflag':mods['WRED']+['weak']}
ck=[];diag=[];forecast=[];sensitivity=[];sectors=[]
def test(df,a,ix,omit=False):
 d=df[(df['index']==ix)&((df.nsec==9) if omit else True)].copy().reset_index(drop=True)
 d['neg5']=(d.m5<0).astype(float);d['lossShock']=d.shock*d.neg5;d['lossDD']=d.dd*d.neg5
 t=d.t.values;y=d.M2.values;mo=d.date.str[:7].values;v=(mo>='2024')&np.isfinite(y)&(y!=0)
 truth=(y[v]>0).astype(float);low=d.weak.values[v]==1
 s=data[(data.area==a)&(data['index']==ix)]
 assert (d.date.values[v]==s.date.values).all()
 p={};errs=[];paths={}
 for name,cols in {**mods,**({} if omit else extra)}.items():
  X=d[cols].values;raw=np.full((len(d),4),np.nan);fixed=raw.copy();chosen=np.zeros(len(d),int)
  for m in sorted(set(mo[mo>='2022'])):
   now=mo==m;cut=d.cut.values[now][0];tr=(t+2<cut)&np.isfinite(y)&(y!=0);val=tr&(mo>='2022')
   mu=X[tr].mean(0);sd=X[tr].std(0).clip(1.e-8);z=(X[tr]-mu)/sd
   co=np.array([solve(z.T@z+np.eye(len(cols))*len(z)*k,z.T@(y[tr]-y[tr].mean()),assume_a='pos') for k in pen])
   raw[now]=y[tr].mean()+((X[now]-mu)/sd)@co.T
   if m>='2024':
    chosen[now]=np.argmin(np.sum((raw[val]-y[val,None])**2,axis=0))
    fixed[now]=((y[val,None]-raw[val])[None,:,:]+raw[now,None,:]>0).mean(1)
  paths[name]=chosen[v];p[name]=fixed[v,chosen[v]]
  if name in mods and not omit:
   errs.append(np.max(abs(p[name]-s[name].values)))
  if name in ['WR','WRED','WED','W','noB','no5']:
   ref='WED' if name=='WRED' else 'W'
   # Keep all four paths until all reference paths exist
   p['fixed_'+name]=fixed[v]
 for k,ref in [('WR','W'),('WRED','WED'),('W','noB'),('noB','W'),('no5','W')]:
  p[k+'_at_'+ref]=p['fixed_'+k][np.arange(v.sum()),paths[ref]]
 p={k:x for k,x in p.items() if not k.startswith('fixed_')}
 loss={k:(x-truth)**2 for k,x in p.items()}
 if omit:
  for k,l,r in [('joint','W','WRED'),('B','noB','W'),('R','WED','WRED'),('E','WRD','WRED'),('D','WRE','WRED')]:
   sensitivity.append([a,ix,k,(loss[l]-loss[r])[low].mean()])
  return
 assert max(errs)<1e-12
 assert np.isfinite(np.array(list(p.values()))).all()
 ck.append([a,ix,len(s),low.sum(),max(errs),s.nsec.min()])
 for label,flag in [('low',low),('all',np.ones(len(s),bool)),('down',low&(s.m5.values<0))]:
  for key,l,r in [('matchR','WED','WRED_at_WED'),('matchRW','W','WR_at_W'),('matchB','noB_at_W','W'),('match5','no5_at_W','W'),('gateR','unconditionalR','WR'),('lossGate','lossGatedR','WR'),('weakVsLoss','negative5','flag'),('RnetFlag','WEDflag','WREDflag'),('RWnetFlag','flag','WRflag')]+[('W_vs_'+k,'W',k) for k in list(extra)+['WR','WRED']]:
   diag.append([a,ix,label,key,l,r,flag.sum(),(loss[l]-loss[r])[flag].mean(),loss[r][flag].mean()])
 forecast.append(pd.concat([s[['area','index','date']].reset_index(drop=True),pd.DataFrame(p)],axis=1))
 if ix=='all':
  for flagname,flag in [('all',low),('disp',low&(s.highdisp.values==1)),('nodisp',low&(s.highdisp.values==0)),('shock',low&(s.shock.values>=1)),('mild',low&(s.shock.values<1)&(s.m5.values<0))]:
   h=s[flag]
   sectors.append([a,flagname,len(h),(h.M2>0).sum(),h.M2.mean()*100,h.lagSpread.mean()*100,(h.lagSpread>0).sum(),h.lagSpread.median()*100])
for a in areas:
 df=build(a)
 for ix in ['all','ex']:
  test(df,a,ix)
  if a=='EU':test(df,a,ix,True)
def save(x,cols,name):pd.DataFrame(x,columns=cols.split()).to_csv(w/(name+'.csv'),index=False)
save(ck,'area ix n low max_abs_diff sectors','checks')
save(diag,'area ix group contrast left right n gain brier_right','extra')
save(sensitivity,'area ix contrast omit_EU_20200605','missing')
save(sectors,'area group n up mean_pct lag_pct lag_wins lag_median_pct','rotation')
write(pd.concat(forecast),'extra_locked')
print(ck,sensitivity)
