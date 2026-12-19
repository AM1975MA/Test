from pathlib import Path
import numpy as np,pandas as pd
D=Path('et161')
rng=np.random.default_rng(161)
quality=[];cover=[];daily=[];ci=[];years=[];offsets=[];direction=[]
def div(a,b):return np.divide(a,b,out=np.full(np.broadcast(a,b).shape,np.nan),where=b!=0)
def save(n,x):pd.DataFrame(x).to_csv(D/(n+'.csv'),index=False,float_format='%.10g')
def ba(p,y):
 a=p>0;b=y>0
 tp=int((a&b).sum());fp=int((a&~b).sum());tn=int((~a&~b).sum());fn=int((~a&b).sum())
 return dict(tp=tp,fp=fp,tn=tn,fn=fn,BA=.5*(tp/(tp+fn)+tn/(tn+fp)),precision=tp/(tp+fp) if tp+fp else np.nan)
def run(m):
 z=dict(np.load(D/(m+'.npz')))
 dates=z['day'][z['i']]
 H=z['H'].tolist()
 R=z['R'];Y=z['y'];P=z['p'];B=z['base']
 main=dates<'2026-10';common=main&np.isfinite(R[:,19])
 for period,u in [('main',main),('oct',~main)]:
    cover.append(dict(m=m,period=period,signals=u.sum(),tickers=len(set(z['j'][u])),days=len(set(dates[u])),missing_vol=(u&~np.isfinite(z['vol'])).sum(),**{'valid'+str(h):(u&np.isfinite(R[:,h-1])).sum() for h in H[:-1]+[25]}))
 days,g=np.unique(dates,return_inverse=True)
 T=len(days);n=int((days<'2026-10').sum())
 def count(x):return np.bincount(g,weights=x,minlength=T)
 def corr(p,y,u):
    a=np.where(u,p,0.).astype(float);b=np.where(u,y,0.).astype(float);N=count(u)
    a-=np.nan_to_num(div(count(a),N))[g];b-=np.nan_to_num(div(count(b),N))[g]
    a[~u]=0;b[~u]=0
    return div(count(a*b),np.sqrt(count(a*a)*count(b*b)))
 def rank(v,method,ascending=True):
    return pd.Series(v).groupby(g).rank(method=method,ascending=ascending).to_numpy()
 known=np.isfinite(z['vol'])
 bins=np.nan_to_num(np.ceil(10*rank(z['vol'],'average')/np.maximum(count(known)[g],1))).astype(int)
 groups=g*11+bins
 top={}
 for j,k in enumerate(H):
    h=k or 5
    p=P[:,j];y=Y[:,H.index(h)]
    top[k]=rank(p,'first',False)<=np.ceil(np.bincount(g)[g]/10)
    for scope,u in [('full',main&np.isfinite(y)),('common',common),('oct',~main&np.isfinite(y)),('renew',common&z['renew'])]:
        if not u.any():continue
        loss=(p[u].astype(float)-y[u])**2
        base=(B[u,j].astype(float)-y[u])**2
        quality.append(dict(m=m,model=k,scope=scope,n=u.sum(),rmse=np.sqrt(loss.mean()),skill=1-loss.mean()/base.mean(),IC=np.nanmean(corr(p,y,u)),**ba(p[u],y[u])))
    for year in ['2024','2025','2026']:
        u=common&((days.astype('U4')==year)[g])
        years.append(dict(m=m,model=k,year=year,n=u.sum(),IC=np.nanmean(corr(p,y,u)),**ba(p[u],y[u])))
 def segment(k,label,a,b,valid,onlyknown=False):
    p=P[:,H.index(k)]
    u=np.isfinite(R[:,valid-1])&(known if onlyknown else True)
    ret=R[:,b-1].astype(float) if a==0 else (1+R[:,b-1].astype(float))/(1+R[:,a-1])-1
    val=np.where(u,ret,0);s=u&top[k];N=count(s)
    binmean=div(np.bincount(groups,weights=val),np.bincount(groups,weights=u))
    ref=div(count(np.where(s,binmean[groups],0)),N)
    allmean=div(count(val),count(u))
    realized=div(count(np.where(s,ret,0)),N)
    ic=corr(p,ret,u)
    if label.startswith('block') or label=='next5_common':
        sub=u&main
        direction.append(dict(m=m,model=k,segment=label,n=sub.sum(),IC=np.nanmean(ic[:n]),**ba(p[sub],ret[sub])))
    daily.append(pd.DataFrame(dict(m=m,date=days,model=k,segment=label,chosen=count(top[k]),valid=N,realized=realized,universe=allmean,control=ref,adj=realized-ref,raw=realized-allmean,IC=ic)))
    return (realized-ref)[:n]
 for k in H:
    h=k or 5
    segment(k,'to_h',0,h,max(20,h))
    segment(k,'next5',h,h+5,h+5)
    segment(k,'next5_common',h,h+5,25)
    segment(k,'to20',0,20,20)
    if h<20:segment(k,'rest20',h,20,20)
 idx=((rng.integers(n,size=(5000,(n+41)//42,1))+np.arange(42))%n).reshape(5000,-1)[:,:n]
 def compare(model,key,d,primary=False):
    alpha=.025/6 if primary else .025
    boot=np.nanmean(d[idx],axis=1)
    lo,hi=np.nanquantile(boot,[alpha,1-alpha])
    ci.append(dict(m=m,model=model,metric=key,primary=primary,days=np.isfinite(d).sum(),delta=np.nanmean(d),lo=lo,hi=hi,**{'y'+year:np.nanmean(d[days[:n].astype('U4')==year]) for year in ['2024','2025','2026']}))
 for k in [5,0]:
    blocks=[segment(k,'block'+str(j+1),5*j,5*j+5,20) for j in range(4)]
    for j,d in enumerate(blocks):compare(k,'block'+str(j+1),d,k==5 and j==1)
    compare(k,'decay',blocks[0]-blocks[1],k==5)
    for j in range(4):compare(k,'known'+str(j+1),segment(k,'known'+str(j+1),5*j,5*j+5,20,True))
    for j in range(20):
        offsets.append(dict(m=m,model=k,offset=j,**{'block'+str(l+1):np.nanmean(d[j::20]) for l,d in enumerate(blocks)}))
    if k==5:baseblocks=blocks
    else:
        for j in range(4):compare(5,'daily_minus_monthly'+str(j+1),baseblocks[j]-blocks[j])
for m in ['USA','EU','TR']:run(m)
w=pd.concat(daily,ignore_index=True)
w.to_csv(D/'daily.csv.gz',index=False,float_format='%.10g',compression=dict(method='gzip',mtime=0))
v=w[w.date<'2026-10'].groupby(['m','model','segment'])
save('segments',v.agg(dict(chosen='sum',valid='sum',realized='mean',universe='mean',control='mean',adj='mean',raw='mean',IC='mean')).reset_index())
for name,x in [('quality',quality),('coverage',cover),('annual',years),('intervals',ci),('offsets',offsets)]:save(name,x)

save('direction',direction)
