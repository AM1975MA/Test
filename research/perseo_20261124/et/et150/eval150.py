from model import *
budgets=np.array([1,2,3,4,5,7,10,15,25,50,100])
names150=['all','full','p30','onset','early','joint','gate']+[n+str(q) for n in ['pause','lead','confirm','filter'] for q in budgets]
def signals(m,d):
    a,b=d['a'],d['b'];edge=d['edge']
    old=np.load(P/(m+'_archive.npz'))['alarms']
    full=np.load(P/(m+'_scores.npy'),mmap_mode='r')
    new=np.load(Q/(m+'_pred.npy'),mmap_mode='r')
    assert hashlib.sha256(new).hexdigest()==pd.read_csv(Q/'lock.csv').set_index('market').loc[m,'sha256']
    out=np.zeros((len(a),len(names150)),np.uint16)
    last=np.zeros((4,len(budgets),d['mask'].shape[1],13),np.int32)
    for t,j in enumerate(d['rows']):
        if not len(j):continue
        sl=slice(edge[t],edge[t+1]);v=new[sl];risk=(d['risk'][t,j,None]&bits)>0
        score=np.stack([full[sl,-1],v[:,1],v[:,2],v[:,0]])
        idx=np.argsort(-np.where(risk,score,-1),axis=1,kind='stable')
        ranks=np.empty_like(idx);np.put_along_axis(ranks,idx,np.arange(len(j))[None,:,None],axis=1)
        n=risk.sum(0);top=ranks<((n+9)//10)
        gate=(v[:,2]>=.5*v[:,0])&((v[:,0]>=v[:,0,opp])|~risk[:,opp])
        fix=np.stack([top[3],top[1],top[2],top[3]&gate])
        out[sl,:3]=np.column_stack([d['risk'][t,j],old[t,j,9],old[t,j,14]])
        out[sl,3:7]=((fix*bits).sum(2)).T
        flags=ranks[:,None]<((budgets[:,None,None]*n+99)//100)
        flags[3]&=gate
        z=last[:,:,j,:];flags&=z<=t
        last[:,:,j,:]=np.where(flags,t+3,z)
        out[sl,7:]=(flags.astype('uint16')@bits.astype('uint16')).reshape(-1,len(j)).T
    np.savez_compressed(Q/(m+'_alerts.npz'),alerts=out,a=a,b=b,names=names150)
    return out
def evaluate(m):
    d=dataset(m);al=signals(m,d);a,b=d['a'],d['b'];day=d['day'];dates=day[a]
    code=np.full_like(d['mask'],-1,dtype=int);code[a,b]=np.arange(len(a))
    good=d['valid']&(d['fam']>=0)
    rows=[];phase=[];sample=[]
    for k,bit in enumerate(bits):
        z=tags[k];i,j=np.nonzero(((d['ph'][:,:,1]&bit)>0)&(day[:,None]>='2024'))
        use=d['ok'][i,j]
        inv=((d['y'][i,j]&bits[opp[k]])>0)&(opp[k]!=k)
        cont=np.zeros(len(i),bool)
        for h in [4,5]:cont[use]|=(d['mask'][i[use]+h,j[use]]&bit)>0
        phase.append([m,z,len(i),use.sum(),(use&inv).sum(),(use&~inv&cont).sum(),(use&~inv&~cont).sum()])
        ix=np.flatnonzero((dates>='2024')&d['ok'][a,b]&((d['risk'][a,b]&bit)>0))
        u,v=a[ix],b[ix];hit=(d['y'][u,v]&bit)>0;early=(d['early'][u,v]&bit)>0
        g=d['g'][u,v];assert np.isfinite(g).all()
        pr=price(g,k);f=(al[ix]&bit)>0
        # first onset only for early precision, any distinct start for coverage
        for period in ['2024','2026']:
            keep=day[u]>=period
            counts=np.stack([f[keep&sel].sum(0) for sel in [np.ones_like(hit),hit,early,pr,hit&pr,early&pr]])
            can=np.zeros(len(i),bool);lead=np.zeros((len(i),len(names150)),np.uint8)
            for h in range(1,6):
                ok=(day[i-h]>=period)&d['ok'][i-h,j]&((d['risk'][i-h,j]&bit)>0)
                can|=ok;loc=code[i[ok]-h,j[ok]];assert (loc>=0).all()
                lead[ok]=np.where((al[loc]&bit)>0,h,lead[ok])
            for l,n in enumerate(names150):rows.append([m,z,period,n,*counts[:,l],can.sum(),(lead[:,l]>0).sum(),(lead[:,l]>=3).sum()])
        if k in [3,11]:
            for n in ['full','early','joint','filter10']:
                sel=f[:,names150.index(n)]
                for c in [1,-1]:
                    threshold=g*c*(1 if k==3 else -1)>=.04
                    sample.append([m,z,n,c,sel.sum(),(sel&threshold).sum(),(sel&threshold&hit).sum(),(sel&threshold&early).sum()])
    print(m,flush=True)
    return rows,phase,sample
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(evaluate,markets))
    for ix,(name,cols) in enumerate([('raw','m tag since model alerts tp early price joint earlyjoint events caught ahead'),('transition','m tag starts observed opposite continued ended'),('tails','m tag model direction alerts move joint earlyjoint')]):
        pd.DataFrame(sum([x[ix] for x in r],[]),columns=cols.split()).to_csv(Q/(name+'.csv'),index=False)
