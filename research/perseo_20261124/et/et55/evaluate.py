from u55 import *
def read(s):return pd.read_csv(O/(s+'.csv'),float_precision='round_trip')
def bf(x,labels,key):
    # Rows are the same calendar months across all comparisons.
    a=np.stack(x,axis=1)
    assert a.shape==(58,len(labels)) and np.isfinite(a).all()
    g=np.random.default_rng(551216);result=[]
    for block in (6,3,12):
        ix=(g.integers(0,58,(12000,(57+block)//block,1))+np.arange(block)).reshape(12000,-1)[:,:58]%58
        mu=a.mean(0);z=a[ix].mean(1)-mu;sd=z.std(0,ddof=1)
        crit=np.quantile(abs(z/np.where(sd>1.e-14,sd,np.inf)).max(1),.95)
        for tag,m,d in zip(labels,mu,sd):
            result.append(dict(family=key,comparison=tag,block=block,estimate=m,low=m-crit*d,high=m+crit*d,identical=d<1.e-14))
    return result
def run():
    a=read('accounts').query('year==2022');z=read('months');f=read('forecasts')
    for df in [a,z,f]:df['id']=df.market+'_'+df.group+'_'+df.model
    y=z.pivot(index='month',columns='id',values='logret')
    metric=a.set_index(['id','scenario'])
    local=[(m+'_BASE_LBON',m+'_BASE_LKX') for m in ['EU','USA','TR']]
    E='EU_BASE_E14'
    pairs=[('F175','F159'),('F191','F175'),('S191','S175')]+local
    for g in ['F175','F191','S175','S191']:pairs.extend([(g+'_LBON','F159'),(g+'_LBON',g+'_LKX')])
    secondary=[('S175','F159'),('S191','F159'),('N2','S191'),('N7','S191'),('N7','F159'),('EU_BASE_PBON','EU_BASE_PKX'),('EU_BASE_LBON','EU_BASE_PBON'),('EU_BASE_LBON','EU_BASE_UNICA'),('EU_BASE_E14','EU_BASE_UNICA'),('EU_BASE_LBON','EU_BASE_E14'),('S175_LBON','S175'),('S191_LBON','S191')]
    def alias(v):
        if v.startswith(('USA_','EU_','TR_')):return v
        v='BASE'+v[4:] if v.startswith('F') else v
        return 'EU_'+v+('_E14' if '_' not in v else '')
    out=[];loss=[];tests=[];labels=[];imp=[]
    for i,(l,r) in enumerate(pairs+secondary):
        left=alias(l);right=alias(r);s=y[left]-y[right]
        delta=metric.loc[left].cagr-metric.loc[right].cagr
        d=metric.loc[left].mdd-metric.loc[right].mdd
        label=l+' vs '+r
        if i<len(pairs):
            tests.append(12*s.values);labels.append(label)
        out.append(dict(comparison=label,primary=i<len(pairs),left=left,right=right,delta=delta.base,delta_mdd=d.base,min_stress=delta.drop('base').min(),worst_dd=d.min(),wins=(s>1.e-12).sum(),log_sum=s.sum(),trim1=s.sum()-s.max(),trim3=s.sum()-s.nlargest(3).sum(),first24=s.iloc[:24].sum(),last34=s.iloc[24:].sum()))
        for month,v in s.items():imp.append(dict(comparison=label,month=month,logdiff=v))
    bands=bf(tests,labels,'annual_log')
    v=f.pivot(index='month',columns='id',values='loss')
    labs=[]
    for l,r in local:
        loss.append(((v[r]-v[l])/v[r].mean()).values);labs.append(l+' vs '+r)
    bands+=bf(loss,labs,'loss_reduction')
    save(bands,'bands');save(out,'comparisons');save(imp,'monthly_effects')
    diagnostics=[]
    for g,h in f.groupby(['market','group']):
        for l,r in [('LBON','LKX'),('PBON','PKX'),('LBON','PBON')]:
            if r not in h.model.values:continue
            u=h[h.model==l].set_index('month');b=h[h.model==r].set_index('month')
            s=b.loss-u.loss
            diagnostics.append(dict(market=g[0],group=g[1],left=l,right=r,skill=s.sum()/b.loss.sum(),brier=1-u.brier.sum()/b.brier.sum(),mse=1-u.mse.sum()/b.mse.sum(),wins=(s>0).sum(),best=s.idxmax(),worst=s.idxmin(),without_best=s.drop(s.idxmax()).sum()/b.loss.drop(s.idxmax()).sum(),without_worst=s.drop(s.idxmin()).sum()/b.loss.drop(s.idxmin()).sum(),extreme=(u.w.isin([0.,.5])).sum()))
    save(diagnostics,'skill')
if __name__=='__main__':run()
