from train import *
from scipy.stats import rankdata
rows=[];rng=np.random.default_rng(151)
for m in markets:
    d=data(m);a,b=d['a'],d['b'];day=d['day'];edge=d['edge']
    v=np.load(Z/(m+'_scores.npy'));g=d['g'][a,b]
    s=np.column_stack([v[:,1:5],v[:,5]-v[:,6],v[:,7]-v[:,8]])
    auc=[]
    for t in np.flatnonzero(day>='2024'):
        sl=slice(edge[t],edge[t+1]);e=abs(g[sl])>=.04;rise=g[sl][e]>0
        l=rise.sum();r=len(rise)-l
        if l*r:auc.append((rankdata(s[sl][e],axis=0)[rise].sum(0)-l*(l+1)/2)/(l*r))
        else:auc.append(np.full(6,np.nan))
    x=np.array(auc);n=len(x);k=21
    ix=((rng.integers(n,size=(3000,-(-n//k),1))+np.arange(k))%n).reshape(3000,-1)[:,:n]
    for j,key in enumerate(['base','sequence','relative','full','direct','hard']):
        z=x[:,j];lo,hi=np.nanpercentile(np.nanmean(z[ix],axis=1),[2.5,97.5])
        rows.append([m,key,np.isfinite(z).sum(),np.nanmean(z),lo,hi])
pd.DataFrame(rows,columns='market model dates auc low high'.split()).to_csv(Z/'paired.csv',index=False)
