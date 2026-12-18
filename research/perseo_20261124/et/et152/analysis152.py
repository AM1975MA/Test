from freeze import *
from scipy.stats import rankdata
def auc(y,x):
    n=y.sum();r=len(y)-n
    return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*r) if n*r else np.nan
def signals():
    f=rd(Z/'forecasts.csv');rows=[];b=[];seq=[]
    for m,h in f.groupby('market'):
        d=np.load('et148/'+m+'_daily.npz');panel=np.load('et149/'+m+'_panel.npz')
        j=pd.Index(d['tick']).get_indexer(h.ticker);i=pd.Index(d['day']).get_indexer(h.prior)
        assert min(j)>=0 and min(i)>=0
        h=h.copy();h['gain']=panel['gain'][i,j]
        g=h[h.R<=20].copy()
        g['int']=g.groupby('date').mag.rank(ascending=False,method='first')
        for label,s in [('20',g),('10',g[g.R<=10]),('11-20',g[g.R>10]),('rest',h[h.R>20]),('high2',g[g.int<=2]),('high10',g[g.int<=10])]:
            u=s.dropna(subset=['mag','gain']);ex=u.gain.abs().values>=.04
            rows.append([m,label,len(s),s.mag.notna().sum(),len(u),ex.sum(),ex.mean(),auc(ex,u.mag.values),u.mag.mean(),(u.gain>=.04).sum(),(u.gain<=-.04).sum()])
            if label not in ['20','high10']:continue
            for dt in sorted(g.date.unique()):
                v=u[(u.date==dt)&(u.gain.abs()>=.04)]
                y=(v.gain.values>0)
                b.append([m,label,dt,len(v),y.sum(),auc(y,-v.ORIG.values),auc(y,v.up.values),auc(y,v.net.values)])
    write(pd.DataFrame(rows,columns='m group total scored valid extreme rate auc mean_score rise fall'.split()),'amplitude')
    x=pd.DataFrame(b,columns='m group date n rise ORIG direction net'.split());write(x,'pairs')
    write(x.groupby(['m','group']).agg(dates=('ORIG','count'),orig=('ORIG','mean'),direction=('direction','mean'),net=('net','mean')).reset_index(),'sign')
def summary():
    x=rd(Z/'legs.csv');a=rd(Z/'accounts.csv')
    rows=[];bands=[];rng=np.random.default_rng(152)
    for (m,r,s),g in x.groupby(['m','rule','scope']):
        v=g.dropna(subset=['gain']);y=v.gain
        rows.append([m,r,s,len(g),len(v),(y<.04).sum(),(y<.04).mean(),(y<0).sum(),(y<=-.04).sum(),(y<=-.04).mean(),v.weight[y<.04].sum()/v.weight.sum(),g.weight.sum()/34])
    l=pd.DataFrame(rows,columns='m rule scope total valid fp rate loss severe severe_rate weighted_fp mean_exposure'.split())
    write(l,'false');write(a.merge(l[l.scope=='plan'],on=['m','rule']),'result')
    for m in ['USA','EU','TR']:
        v=rd(Z/('nav_'+m+'.csv'));v=v.groupby(v.date.str[:7]).first().drop(columns='date')
        x=np.diff(np.log(v),axis=0);assert len(x)==34
        idx=((rng.integers(34,size=(12000,6,1))+np.arange(6))%34).reshape(12000,-1)[:,:34]
        for j,r in enumerate(v.columns):
            for base in ['UNICA','ORIG','I2','I20','C']:
                if r==base:continue
                dif=(x[:,j]-x[:,v.columns.get_loc(base)])*10000
                lo,hi=np.percentile(dif[idx].mean(1),[2.5,97.5])
                bands.append([m,r,base,(dif>1e-8).sum(),dif.mean(),lo,hi])
    write(pd.DataFrame(bands,columns='m rule base wins mean_bp low high'.split()),'bands')
if __name__=='__main__':signals();summary()
