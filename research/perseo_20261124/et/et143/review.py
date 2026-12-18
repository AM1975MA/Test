from evaluate import *
from scipy.stats import spearmanr
def check():
    a=readset().merge(pd.read_csv(D/'policy.csv').drop(columns='old'),on=key)
    ar=[];names=[];year=[];results=[]
    for m in markets:
        b=a[a.market==m].copy();ix=(b.date>='2024')&b.target.notna()
        v=b[ix];t=v.target.values
        x=pd.read_csv(D/(m+'.csv')).values[ix]
        d=np.zeros((34,2+435*2))
        hit=.5+.5*np.sign(x-.5)*(2*t[:,None]-1)
        ix2=calendar.get_indexer(v.date.str[:7])
        d[ix2,:2]=np.c_[t,1-t]
        d[ix2,2:]=(hit[:,30:,None]-hit[:,np.array(pairs)]).reshape(len(t),-1)
        ar.append(d)
        names.extend([m+'_'+labels[30+j]+'__'+cols[k] for j,p in enumerate(pairs) for k in p])
        ba=.5*(hit[t==1].mean(0)+hit[t==0].mean(0))
        data=pd.read_csv(D/'fixed.csv')
        assert np.allclose(data[data.market==m].BA,ba)
        top=30+ba[30:].argmax()
        for yr in ['2024','2025','2026','all']:
            mask=v.date.str[:4].eq(yr).values if yr!='all' else np.ones(len(t),bool)
            for j in [top,*pairs[top-30]]:
                year.append([m,yr,labels[j],int(sum(mask&(t==1))),int(sum(mask&(t==0))),sum(hit[mask&(t==1),j]),sum(hit[mask&(t==0),j]),sum(v.loc[mask,'G_id']==labels[j])])
    mat=np.array(ar)
    def fn(w):
        den=w@mat[:,:,:2].transpose(1,0,2).reshape(34,6)
        good=(den>0).all(1);den=den[good].reshape(-1,3,2)
        weights=.5*np.einsum('bmc,mtc->bmt',1/den,mat[:,:,:2])*w[good,None,:]
        return np.concatenate([weights[:,j]@mat[j,:,2:] for j in range(3)],axis=1)
    h=boot(143,fn,names,'increment')
    print(h.groupby('test').low.min().gt(0).sum(),h[h.test.str.startswith('USA_hi+shape__')])
    s=save('winners',year,'market period model up dn hit_up hit_dn chosen')
    print(s.query("market=='USA'"))
    f=panel();scores=pd.read_csv(D/'panel.tmp.gz',float_precision='round_trip').set_index('row')
    f=f[f.valid&f.complete&(f.date>='2024')].join(scores)
    for (m,dt),g in f.groupby(key):
        for scope,v in [('all',g),('ten',g[g.R])]:
            u=v[v.up|v.dn]
            for k in ['all','ten','raw']:
                x=u.p if k=='raw' else u[k+'_up']
                auc=roc_auc_score(u.up,x) if u.up.nunique()>1 else np.nan
                results.append([m,dt,scope,k,len(u),auc])
    z=save('tails',results,'market date scope train n auc')
    print(z.groupby(['market','scope','train']).auc.agg(['mean','count']).round(4))
    # Cross-check raw return labels and common sample.
    allf=read('forecast');y=read('outcome')
    allf=allf[allf.rep&y.valid].groupby(key)
    for (m,dt),g in f.groupby(key):
        if dt==f.loc[f.market==m,'date'].min():dates,tick,c,vol=bars(m)
        pop=allf.get_group((m,dt))
        j=tick.get_indexer(pop.ticker)
        assert j.min()>=0
        ret=c[dates.get_loc(pd.Timestamp(g.end.iloc[0])),j]/c[dates.get_loc(pd.Timestamp(dt)),j]-1
        diff=g.gain-np.median(ret)
        assert (g.up==(diff>=.05)).all() and (g.dn==(diff<=-.05)).all()
    print('OK')
if __name__=='__main__':check()
