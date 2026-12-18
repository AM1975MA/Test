"""Descriptive control after the primary measures: isolate repeated warnings."""
from online import *
def run(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    panel=np.load(P/(m+'_panel.npz'));gain=panel['gain']
    _,y,ok=target(d,5);al=np.load(P/(m+'_archive.npz'))['alarms']
    good=(d['fam']>=0)&d['valid'];origins=np.where(ok&(day[:,None]>='2024'),d['risk'],0)
    active=d['start']*good*prior(good,1)*prior(good,2)
    raw=np.load(P/(m+'_scores.npy'),mmap_mode='r')
    i,j=np.nonzero(d['risk'])
    threshold=np.zeros_like(d['risk']);threshold[i,j]=(al[i,j,9]&((raw[:,9]>=.30)*bits).sum(axis=1)).astype('uint16')
    rows=[];xx=[]
    for k,b in enumerate(bits):
        r,c=np.nonzero(((active&b)>0)&(day[:,None]>='2024'))
        for name,ids in [('ref',al[:,:,0]),('full',al[:,:,9]),('high',threshold)]:
            v=(ids&b)>0
            for wait in [0,2,5]:
                signals=v.copy()
                if wait:
                    until=np.zeros(N,int)
                    for t in range(T):
                        signals[t]&=until<=t
                        until[signals[t]]=t+wait+1
                if name=='high' and wait==5:assert np.array_equal(signals,(al[:,:,-1]&b)>0)
                hit=signals&((origins&b)>0)
                warned=np.zeros(len(r),bool);can=warned.copy()
                for lag in range(1,6):
                    can|=(origins[r-lag,c]&b)>0
                    warned|=hit[r-lag,c]
                captured=(y[hit]&b)>0
                rows.append([m,tags[k],name,wait,len(captured),captured.sum(),(~captured).sum(),can.sum(),warned.sum()])
        for name,idx in [('all',None),('ref',0),('full',9),('abstain',14)]:
            mask=((origins&b)>0)&np.isfinite(gain)
            if idx is not None:mask&=(al[:,:,idx]&b)>0
            g=gain[mask]
            if len(g):xx.append([m,tags[k],name,len(g),(g>0).mean(),(g>=.04).mean(),(g<=-.04).mean(),g.mean(),np.median(g)])
    return rows,xx
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(run,markets))
    x=pd.DataFrame(sum([s for s,q in r],[]),columns='m tag model wait alerts tp fp available warned'.split())
    write(x,'cooldown')
    write(pd.DataFrame(sum([q for s,q in r],[]),columns='m tag model n positive up4 down4 mean median'.split()),'price')
    g=x.groupby(['model','wait'])[['alerts','tp','fp','available','warned']].sum()
    print(g.assign(precision=g.tp/g.alerts,recall=g.warned/g.available).round(4))
