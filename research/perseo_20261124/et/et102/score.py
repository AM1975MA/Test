"""Directional predictive errors and opportunity costs, per decision at the same initial NAV."""
from freeze import *
def main():
    p=get('plans');y=prior.get('targets')
    scores=[];out=[];cal=[]
    for scope in ['native','monthly']:
        a=p.merge(y.query('scope==@scope'),on=ID,how='left',validate='1:1')
        a['ok']=a.allowed & a.valid.eq(True) & a.net.notna()
        a['take']=a.S!=0
        g=a[a.ok].copy()
        assert g[['model','hist_mean']].notna().all().all() and (g.n_hist>=12).all()
        assert (g['last_mean']<g.cut).all() and g.error.max()<1e-10
        g['mse']=1e8*(g.net-g.model)**2
        g['vs_zero']=1e8*g.net**2-g.mse;g['vs_mean']=1e8*(g.net-g.hist_mean)**2-g.mse
        if scope=='native':
            put(g[K+['month','mse','vs_zero','vs_mean']],'predictive')
            put(a,'details')
        for s,cut in [('all','2022'),('since24','2024')]:
            for m,u in g[g.date>=cut].groupby('market'):
                scores.append(dict(scope=scope,sample=s,market=m,n=len(u),mse=u.mse.mean(),
                   vs_zero=u.vs_zero.mean(),vs_mean=u.vs_mean.mean(),mae=(u.net-u.model).abs().mean()*1e4,
                   rmse=np.sqrt(u.mse.mean()),rmse_zero=np.sqrt((u.mse+u.vs_zero).mean()),
                   rmse_mean=np.sqrt((u.mse+u.vs_mean).mean()),sign=(u.model*u.net>0).mean(),
                   spearman=u.net.corr(u.model,method='spearman'),mean_pred=u.model.mean()*1e4,
                   mean_net=u.net.mean()*1e4,bias=(u.model-u.net).mean()*1e4))
                if s=='all':
                    for b,d in u.groupby(pd.cut(u.model*1e4,[-np.inf,-25,0,25,np.inf],right=False),observed=True):
                        cal.append(dict(scope=scope,market=m,interval=str(b),n=len(d),pred=d.model.mean()*1e4,
                                        actual=d.net.mean()*1e4,hit=(d.net>0).mean()))
                for k,v in [('all',u),('selected',u[u['take']]),('rejected',u[~u['take']])]:
                    out.append(dict(scope=scope,sample=s,market=m,group=k,n=len(v),win=(v.net>1e-12).sum(),
                        lost=(v.net< -1e-12).sum(),avoided=-1e4*v.net.clip(upper=0).sum(),missed=1e4*v.net.clip(lower=0).sum(),
                        total=v.net.sum()*1e4,mean=v.net.mean()*1e4,median=v.net.median()*1e4,
                        **{f+'_bp':v[f].mean()*1e4 for f in ['add','loss','avoid','give','other','fee','model','hist_mean','cost']}))
    for k,data in [('scores',scores),('attribution',out),('calibration',cal)]:put(data,k)
    for k in ['scores','attribution']:print(get(k).query('scope=="native" and sample=="all"').round(3).to_string(index=False))
if __name__=='__main__':main()
