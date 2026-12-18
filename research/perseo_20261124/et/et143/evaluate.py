from panel import *
from sklearn.metrics import adjusted_mutual_info_score,roc_auc_score
calendar=pd.period_range('2024-01','2026-10',freq='M').astype(str)
def save(name,rows,columns):
    r=pd.DataFrame(rows,columns=columns.split());r.to_csv(D/(name+'.csv'),index=False,float_format='%.10g');return r
def boot(seed,fn,names,file):
    rng=np.random.default_rng(seed);mu=fn(np.ones((1,34)))[0];out=[]
    for l in [3,6,12]:
        ids=((rng.integers(34,size=(12000,-(-34//l),1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.zeros((12000,34));np.add.at(w,(np.arange(12000)[:,None],ids),1)
        b=fn(w);b=b[np.isfinite(b).all(1)];sd=b.std(0,ddof=1);ok=sd>1e-10
        crit=np.quantile(abs((b[:,ok]-mu[ok])/sd[ok]).max(1),.95)
        for k,name in enumerate(names):
            r=crit*sd[k] if ok[k] else np.nan
            out.append([name,l,len(b),mu[k],mu[k]-r,mu[k]+r])
    return save(file,out,'test block valid diff low high')
def paneltest():
    f=panel();f=f[f.date>='2024'].copy()
    a=pd.read_csv(D/'panel.tmp.gz',float_precision='round_trip').set_index('row')
    assert set(f.index)==set(a.index)
    f=f.join(a)
    out=[];counts=[];common=[]
    for m in markets:
        u=f[f.market==m]
        for scope,v in [('all',u),('ten',u[u.R])]:
            for sample,z in [('available',v[v.valid]),('common',v[v.valid&v.complete]),('vote',v[v.valid&v.target.notna()])]:
                counts.append([m,scope,sample,z.date.nunique(),len(z),z.ticker.nunique(),int(z.up.sum()),int(z.dn.sum()),int((z.gain>0).sum()),z.groupby('date').size().min(),z.groupby('date').size().max()])
            for d,g in v[v.valid].groupby('date'):
                complete=g.complete.iloc[0]
                for k in ['all','ten','hist','raw']:
                    p=g.p if k=='raw' else g[k+'_up']
                    b=((p-g.up)**2).mean()
                    auc=roc_auc_score(g.up,p) if g.up.nunique()>1 else np.nan
                    if k=='raw':pos=rho=mae=np.nan
                    else:
                        pos=((g[k+'_pos']-(g.gain>0).astype(float))**2).mean()
                        rho=g.gain.corr(g[k+'_gain'],method='spearman') if g[k+'_gain'].nunique()>1 else 0
                        mae=abs(g.gain-g[k+'_gain']).mean()
                    out.append([m,scope,d,int(complete),k,len(g),auc,b,pos,rho,mae])
        for d,g in u[u.valid].groupby('date'):
            delta=int(g.up.sum())-int(g.dn.sum())
            if delta:common.append([m,d,int(delta>0)])
    save('all_majority',common,'market date positive')
    c=save('coverage',counts,'market scope sample months rows distinct_tickers up dn pos min_n max_n')
    print(c.to_string(index=False))
    z=save('panel_months',out,'market scope date complete train n auc up_brier pos_brier rho mae')
    measures=['auc','up_brier','pos_brier','rho','mae']
    s=pd.concat([g.groupby(['market','scope','train'])[measures].mean().reset_index().assign(period=p) for p,g in [('common',z[z.complete==1]),('available',z)]])
    s.to_csv(D/'panel_summary.csv',index=False)
    print(s.query("period=='common'").round(5).to_string(index=False))
    z=z[z.complete==1].copy();z['month']=z.date.str[:7]
    h=z.pivot(index='month',columns=['market','scope','train'],values=measures).reindex(calendar)
    data={}
    for m in markets:
        for scope in ['all','ten']:
            for met in measures:
                data[m+'_'+scope+'_'+met]=(h[met,m,scope,'all']-h[met,m,scope,'ten'])*(1 if met in ['auc','rho'] else -1)
    x=pd.DataFrame(data)
    def fn(w):
        with np.errstate(invalid='ignore',divide='ignore'):
            return (w@x.fillna(0).values)/(w@x.notna().values.astype(float))
    r=boot(1436,fn,list(x),'panel_bands')
    print(r.groupby('test').agg({'diff':'mean','low':'min','high':'max'}).query("low>0 or high<0").round(5))
if __name__=='__main__':paneltest()
