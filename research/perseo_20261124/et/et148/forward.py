"""Exploratory post-lock diagnostic: price change after the alarm."""
from learn import *
def check(m):
    d=inputs(m);day=d['day'];t=d['tick'];dates,names,c,_=raw(m)
    prices=c[dates.get_indexer(day),:][:,names.get_indexer(t)]
    end,y,ok=target(d,5)
    i,j=np.nonzero(ok&(d['risk']>0)&(day[:,None]>='2024'))
    ret=prices[i+5,j]/prices[i,j]-1
    assert np.isfinite(ret).all()
    alarm=np.load(O/(m+'_alerts.npz'))['5'][i,j]
    decline=np.log(prices[i,j]/prices[i-10,j])<=-.03
    out=[]
    for tag in ['R1','R4','D4','D3','S1']:
        b=1<<tags.index(tag)
        for conditional in ([False,True] if tag=='R1' else [False]):
            for alarmed in [False,True]:
                use=(d['risk'][i,j]&b)>0
                if conditional:use&=decline
                if alarmed:use&=(alarm&b)>0
                x=ret[use]
                out.append([m,tag,conditional,alarmed,len(x),((y[i[use],j[use]]&b)>0).mean(),(x>0).mean(),(x>=.04).mean(),(x<=-.04).mean(),np.median(x),x.mean()])
    return out
if __name__=='__main__':
    save(pd.DataFrame(sum([check(m) for m in markets],[]),columns='m tag decline3 alert_only n hit positive up4 down4 median mean'.split()),'forward')
