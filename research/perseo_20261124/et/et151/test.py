from train import *
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
def ranks(s):
    return np.argsort(np.argsort(-s,axis=0,kind='stable'),axis=0)+1
def run(m):
    d=data(m);a,b=d['a'],d['b'];day=d['day'];edge=d['edge']
    v=np.load(Z/(m+'_scores.npy'));assert hashlib.sha256(v).hexdigest()==pd.read_csv(Z/'lock.csv').set_index('m').loc[m,'digest']
    old=np.load(Q/(m+'_pred.npy'),mmap_mode='r')
    risk=d['risk'][a,b];eligible=risk!=0;ref=np.zeros((len(a),2));ref[eligible]=old[:,2][:,[3,11]]
    g=d['g'][a,b];ok=np.isfinite(g)&(day[a]>='2024')
    ext=abs(g)>=.04;dec=np.zeros(len(v),bool);out=[];curves=[]
    for i,j in zip(edge[:-1],edge[1:]):dec[i:j]=ranks(v[i:j,0])<=((j-i+9)//10)
    for yr in ['all','2024','2025','2026']:
        for scope,flag in [('all',ok),('decile',ok&dec)]:
            use=flag&((day[a].astype('U4')==yr) if yr!='all' else True)
            ix=use&ext;y=g[ix]>0
            for name,p in zip(['freq','base','sequence','relative','full','direct','hard'],[v[:,9],*v[:,1:5].T,v[:,5]-v[:,6]+.5,v[:,7]-v[:,8]+.5]):
                pred=p[ix]>.5
                out.append([m,yr,scope,name,use.sum(),len(y),y.sum(),ext[use].mean(),roc_auc_score(ext[use],v[use,0]),roc_auc_score(y,p[ix]),balanced_accuracy_score(y,pred),(pred==y).mean(),pred[y].mean(),(~pred[~y]).mean()])
    for k,sign in [(3,1),(11,-1)]:
        side=int(sign<0);candidate=(risk&bits[k])>0
        target=((d['early'][a,b]&bits[k])>0)&(g*sign>=.04)
        prob=v[:,4] if sign>0 else 1-v[:,4]
        values=np.column_stack([ref[:,side],v[:,0]*prob,v[:,5+side],v[:,7+side],v[:,7+side]])
        methods=['ET150','two','direct','hard','gate']
        ids=np.flatnonzero(candidate);days=a[ids];cuts=np.r_[0,np.flatnonzero(np.diff(days))+1,len(ids)]
        rank=np.empty_like(values);n=np.ones(len(a))
        for i,j in zip(cuts[:-1],cuts[1:]):
            ix=ids[i:j];rank[ix]=ranks(values[ix]);n[ix]=len(ix)
        # sort origins by minimum daily percentile budget
        u=np.flatnonzero(ok&candidate)
        for l,name in enumerate(methods):
            w=u if name!='gate' else u[prob[u]>.5]
            cost=(rank[w,l]-1)/n[w]
            order=np.argsort(cost);ix=w[order]
            sums=np.cumsum(np.column_stack([target[ix],g[ix]*sign>=.04,g[ix]*sign<=-.04,(d['y'][a[ix],b[ix]]&bits[k])>0]),axis=0)
            for q in [0,.001,.005,.01,.02,.03,.04,.05,.06,.07,.08,.09,.10,.12,.15,.20,.30,.50,1]:
                h=np.searchsorted(cost[order],q)
                hit,pricehit,wrong,tag=sums[h-1] if h else [0]*4
                curves.append([m,tags[k],name,q,len(u),target[u].sum(),h,hit,h-hit,pricehit,wrong,tag])
    return out,curves
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(run,markets))
    x=pd.DataFrame(sum([s[0] for s in r],[]),columns='market year scope model n extreme rising rate auc_mag auc_dir BA accuracy sensitivity specificity'.split())
    x.to_csv(Z/'direction.csv',index=False)
    f=pd.DataFrame(sum([s[1] for s in r],[]),columns='market tag model budget n targets alerts tp fp correct opposite taghit'.split())
    f.to_csv(Z/'curve.csv',index=False)
    rows=[]
    for (m,k),z in f.groupby(['market','tag']):
        ref=z[(z.model=='ET150')&(z.budget==.10)].iloc[0]
        for col in ['tp','fp']:
            for name,h in z.groupby('model'):
                if h[col].max()<ref[col]:continue
                high=h[h[col]>=ref[col]].iloc[0];low=h[h[col]<ref[col]].iloc[-1]
                weight=(ref[col]-low[col])/(high[col]-low[col])
                rows.append([m,k,name,col,*[low[c]*(1-weight)+high[c]*weight for c in ['tp','fp','correct','opposite']]])
    pd.DataFrame(rows,columns='market tag model equal tp fp correct opposite'.split()).to_csv(Z/'matched.csv',index=False)
