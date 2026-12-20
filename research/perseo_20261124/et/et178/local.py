"""Esiti di singole origini dopo il blocco delle previsioni, in rendimenti logaritmici."""
from base178 import *
def bands(df,kind):
    df=df.dropna()
    n=len(df);x=df.to_numpy();means=x.mean(0)
    rng=np.random.default_rng(20261212);rows=[]
    for b in (6,3,12):
        ix=((rng.integers(0,n,(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        draws=x[ix].mean(1);sd=draws.std(0,ddof=1);z=sd>1.e-13
        critical=np.quantile((abs(draws[:,z]-means[z])/sd[z]).max(1),.95) if z.any() else np.nan
        for k,key in enumerate(df):
            estimate=means[k];half=critical*sd[k] if n>=24 and z[k] else np.nan
            rows.append(dict(family=kind,m=key[0],ref=key[1],block=b,months=n,estimate=estimate,sd=sd[k],crit=critical,lo=estimate-half,hi=estimate+half))
    return pd.DataFrame(rows)
def families(data):
    all_bands=[];stability=[];year=[]
    for name,obj in data.items():
        all_bands.append(bands(pd.DataFrame(obj),name))
        for (m,ref),series in obj.items():
            v=series.dropna();x=v.sort_values(ascending=False,kind='stable')
            stability.append(dict(family=name,m=m,ref=ref,n=len(x),mean=x.mean(),positive=(x>0).sum(),
                  zero=(x==0).sum(),best3=' '.join(x.index[:3]),without_best3=x.iloc[3:].mean(),without_worst3=x.iloc[:-3].mean()))
            for yr,t in v.groupby(v.index.str[:4]):
                year.append(dict(family=name,m=m,ref=ref,year=yr,n=len(t),mean=t.mean()))
    return pd.concat(all_bands,ignore_index=True),pd.DataFrame(stability),pd.DataFrame(year)



def selected(a,code):
    return a[np.arange(len(a)),np.asarray(code,int)]
def local():
    b=join('branches');p=read('predictions');old=rd('et177/isolated.csv')[K+['y','scored']]
    a=p.merge(b,on=K,validate='1:1').merge(old,how='left',on=K,validate='1:1',indicator=True)
    assert len(a)==479 and np.array_equal(a._merge=='both',a.B==1)
    a=a.drop(columns='_merge');a['valid']=a.available&a.mature
    a['month']=a.date.str[:7]
    v=a[['v'+str(j) for j in range(5)]].to_numpy()
    a['best']=np.argmax(v>=v.max(1,keepdims=True)-1.e-12,axis=1)
    a['max_gain']=v.max(1)
    for k in ('p','t','f','zero'):
        y=0. if k=='zero' else a[[k+str(j) for j in range(1,5)]].to_numpy()
        a['error_'+k]=((y-v[:,1:])**2).mean(1)
    for arm in POL:
        a['gain_'+arm]=selected(v,a['signal_'+arm])
    a['gap']=a.max_gain-a.gain_V
    a['early_V']=selected(a[['early'+str(j) for j in range(5)]].to_numpy(),a.signal_V)
    a['forecast_V']=selected(np.column_stack([np.zeros(len(a)),a[['p1','p2','p3','p4']]]),a.signal_V)
    save(a,'outcomes.csv.gz')
    data={name+'_'+s:{} for name in ['loss','value'] for s in ['all','start']}
    points=[];choices=[];detail=[];wins=[];counts=[];alerts=[]
    for m in M:
        w=a[a.m==m]
        for tag,z in [('all',w),('start',w[w.age==0]),('alert',w[w.B==1])]:
            u=z[z.valid];months=u.groupby('month')
            counts.append(dict(m=m,sample=tag,total=len(z),available=z.available.sum(),mature=z.mature.sum(),
                          valid=len(u),plans=u.plan.nunique(),months=u.month.nunique(),actions=(z.V!=0).sum()))
            means=months[['error_p','error_t','error_f','error_zero','gain_V','gain_T','early_V','max_gain','gap','forecast_V']].mean()
            points.append(dict(m=m,sample=tag,n=len(u),**means.mean().to_dict(),versus_T=(means.gain_V-means.gain_T).mean()))
            if tag!='alert':
                for ref,k in [('zero','zero'),('mean','f'),('T','t')]:
                    data['loss_'+tag][m,ref]=means['error_'+k]-means.error_p
                data['value_'+tag][m,'zero']=means.gain_V
                data['value_'+tag][m,'T']=means.gain_V-means.gain_T
            for j in range(5):
                r=u[u.signal_V==j];g=r.gain_V
                wins.append(dict(m=m,sample=tag,code=j,chosen=len(r),best=(u.best==j).sum(),hits=(g>1.e-10).sum(),
                    harmful=(g< -1.e-10).sum(),winner=(g>=r.max_gain-1.e-10).sum(),early=r.early_V.mean(),
                    forecast=r.forecast_V.mean(),avg=g.mean(),gap=r.gap.mean(),all_avg=u['v'+str(j)].mean()))
        for arm in POL+['J']:
            z=w[w[arm]!=0];u=z[z.valid];ac=u[arm]
            g=selected(u[['v0','v1','v2','v3','v4']].values,ac)
            ge=selected(u[['early0','early1','early2','early3','early4']].values,ac)
            choices.append(dict(m=m,arm=arm,n=len(z),plans=w.plan.nunique(),valid=len(u),hits=(g>1.e-10).sum(),
                      zero=(abs(g)<=1.e-10).sum(),bad=(g< -1.e-10).sum(),avg=g.mean() if len(g) else np.nan,
                      pre=ge.mean() if len(ge) else np.nan,**{'n'+str(j):(z[arm]==j).sum() for j in range(1,5)}))
            for j in range(1,5):
                mask=ac.values==j;gj=g[mask];eg=ge[mask];x=u[mask]
                if not len(gj):continue
                detail.append(dict(m=m,arm=arm,action=j,n=len(x),good=(gj>1.e-10).sum(),bad=(gj< -1.e-10).sum(),
                  zero=(abs(gj)<=1.e-10).sum(),mean=gj.mean(),pre=eg.mean(),reversal=((eg>1.e-10)&(gj< -1.e-10)).sum(),
                  expected=x['p'+str(j)].mean(),best=(gj>=x.max_gain.values-1.e-10).sum(),regret=(x.max_gain.values-gj).mean()))
        for tag,z in [('all',w[w.B==1]),('both',w[(w.B==1)&(w.y==3)]),('single',w[(w.B==1)&w.y.isin([1,2])]),('none',w[(w.B==1)&(w.y==0)])]:
            u=z[z.valid]
            alerts.append(dict(m=m,sample=tag,total=len(z),n=len(u),plans=u.plan.nunique(),called=u.signal_V.ne(0).sum(),
                       joint=(u.signal_V>=3).sum(),first=u.V.ne(0).sum(),first_joint=(u.V>=3).sum(),
                       good=(u.gain_V>1.e-10).sum(),bad=(u.gain_V< -1.e-10).sum(),possible=(u.max_gain>1.e-10).sum(),
                       half=(u.v3>1.e-10).sum(),exit=(u.v4>1.e-10).sum(),subtotal=u.gain_V.sum()))
    iv,st,ys=families(data)
    for k,obj in [('local_bands',iv),('local_stability',st),('local_years',ys),('local',points),
                ('coverage',counts),('choices',choices),('per_action',detail),('diagnosis',wins),('alerts',alerts)]:
        save(obj,k+'.csv')
    print(pd.DataFrame(counts).to_string(index=False))
    print(pd.DataFrame(points).query("sample=='all'").round(7).to_string(index=False))
    print(pd.DataFrame(choices).query("arm=='V'").round(6).to_string(index=False))
if __name__=='__main__':local()
