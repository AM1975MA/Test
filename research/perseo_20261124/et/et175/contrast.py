"""F1 e F2. La tabella degli abbinamenti è già stata depositata prima degli esiti."""
from infer import read,rd,save,D,M,families
from freeze import K
import pandas as pd,numpy as np
x=rd(D/'pred.csv.gz').merge(rd(D/'outcomes.csv.gz'),on=K,validate='1:1')
q=x[x.event & (x.label>=0)].copy()
q['month']=q.date.str[:7]
rows=[]
for (m,month),z in q.groupby(['market','month']):
    row=dict(m=m,month=month,n=len(z))
    t=z.label.to_numpy();a=t==0;r=t==1;clear=t!=2
    for model in ['T','V','S']:
        p=z[[model+j for j in 'aro']].to_numpy()
        y=p[clear,0]/(p[clear,0]+p[clear,1])
        row['binary'+model]=np.mean((y-a[clear])**2)
        row['three'+model]=np.mean(np.sum((p-np.eye(3)[t])**2,axis=1))
        row['rev'+model]=np.mean((r-p[:,1])**2)
        row['acc'+model]=np.mean((a-p[:,0])**2)
        row['correct'+model]=np.mean((r==(p[:,1]>.5))*(p[:,1]!=.5)+.5*(p[:,1]==.5))
        row['win'+model]=np.mean((a[clear]==(y>.5))*(y!=.5)+.5*(y==.5))
    rows.append(row)
scores=pd.DataFrame(rows)
p=rd(D/'matches.csv.gz');v=p[p.low.notna()].copy()
mrows=[]
for k in ['high','low']:
    v=v.merge(x[['market','date','ticker','label','ret']].rename(columns={'market':'m','ticker':k,'label':k+'label','ret':k+'ret'}),
              on=['m','date',k],validate='m:1',how='left')
    assert v[k+'label'].notna().all()
v['usable']=(v.highlabel>=0)&(v.lowlabel>=0)
for (m,month),g in v.groupby(['m','month']):
    z=g[g.usable]
    if z.empty:continue
    row=dict(m=m,month=month,n=len(z),unique_low=z.low.nunique(),most_used=z.low.value_counts().max(),
             mean_dz=z.dz.mean(),mean_dv=z.dv.mean())
    for k in ['high','low']:
        row['acc'+k]=(z[k+'label']==0).mean();row['rev'+k]=(z[k+'label']==1).mean()
        row['ret'+k]=z[k+'ret'].mean();row['mag'+k]=z[k+'ret'].abs().mean()
    mrows.append(row)
b=pd.DataFrame(mrows)
new={'V_T':{},'match':{}};summary=[];count=[]
for m in M:
    h=scores[scores.m==m].set_index('month')
    g=b[b.m==m].set_index('month')
    sub=read('scores').query("m==@m and group=='main'").set_index('month')
    for k in ['V','T','S']:
        for name,tag in [('binary','bi'),('three','br')]:assert np.allclose(h[name+k],sub.loc[h.index,tag+k])
    for name in ['binary','three','rev','acc','correct','win']:
        gain=h[name+'T']-h[name+'V']
        if name in ['binary','three','rev']:new['V_T'][m,name]=gain
        summary.append(dict(m=m,test=name,months=len(h),T=h[name+'T'].mean(),V=h[name+'V'].mean(),S=h[name+'S'].mean(),
                     reduction_V_T=1-h[name+'V'].mean()/h[name+'T'].mean() if name not in ['correct','win'] else np.nan))
    row=dict(m=m,events=(p.m==m).sum(),matched=(v.m==m).sum(),scored=g.n.sum(),months=len(g),unique_low_month=g.unique_low.sum(),
           most_used=g.most_used.max(),mean_dz=g.mean_dz.mean(),mean_dv=g.mean_dv.mean())
    for name in ['acc','rev','mag','ret']:
        gain=g[name+'high']-g[name+'low']
        new['match'][m,name]=gain
        row[name+'_rise']=g[name+'high'].mean();row[name+'_quiet']=g[name+'low'].mean();row[name+'_diff']=gain.mean()
    count.append(row)
I,L,Y=families(new)
for key,obj in [('contrast',summary),('match_summary',count),('contrast_month',scores),('match_month',b),('f_intervals',I),('f_stability',L),('f_year',Y)]:
    save(obj,key+'.csv')
print(pd.DataFrame(summary).round(5).to_string(index=False))
print(pd.DataFrame(count).round(5).to_string(index=False))
print(I[I.block.eq(6)][['family','m','ref','months','estimate','lo','hi']].round(5).to_string(index=False))
