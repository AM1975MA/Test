from ciclo import *
def run():
    data=np.load(tmp/'input.npz')
    seq=data['phase'];when=data['when']
    P=data['P'][test]
    D=dates[ix[test]]
    pairs=pd.read_csv('eq02/out/A/coppie.csv')
    g=pd.Index(names).get_indexer(pairs[['a','b']].values.ravel()).reshape(-1,2)
    assert (g>=0).all() and (pd.to_datetime(pairs.piano)==D).all()
    r=o[ix[test]+21]/o[ix[test]]-1
    alert=lambda a:(a>=4)&(a<=6)
    early=np.array([alert(seq[when[:,0]==u]).any(axis=0) for u in test])
    end=alert(P)
    summary=[];phase=[];control=[]
    for group,indices in [('EQ02',g),('catalogo',np.tile(np.arange(n),(len(test),1)))]:
        def take(x):return x[np.arange(len(test))[:,None],indices]
        y=take(r)
        for h,lev in enumerate(['T','C','M','TCM']):
            final=take(end[:,:,h] if h<3 else end.any(axis=2))
            mid=take(early[:,:,h] if h<3 else early.any(axis=2))
            for period,mask in [('tutto',np.ones(len(test),bool)),('2026',D.year==2026)]:
                for key,sel in [('finale',final),('solo_prima',mid&~final),('mai',~mid&~final)]:
                    a=sel&mask[:,None]
                    v=y[a]
                    summary.append(dict(group=group,level=lev,period=period,signal=key,n=len(v),months=(a.sum(axis=1)>0).sum(),
                         losses=(v<0).sum(),wins=(v>0).sum(),below10=(v<=-.10).sum(),
                         rate=(v<0).mean() if len(v) else np.nan,mean=v.mean() if len(v) else np.nan))
            if h<3:
                for p,label in enumerate(phases):
                    keep=take(P[:,:,h])==p
                    x=y[keep]
                    phase.append(dict(group=group,level=lev,phase=p+1,label=label,n=len(x),months=keep.any(axis=1).sum(),
                        p_loss=(x<0).mean() if len(x) else np.nan,mean=x.mean() if len(x) else np.nan))
            if group=='EQ02' and h==3:
                for j,u in enumerate(test):
                    for z,i in enumerate(g[j]):
                        control.append(dict(plan=D[j],ticker=names[i],final=final[j,z],early=mid[j,z],r21=r[j,i]))
    save(summary,'allarmi');save(phase,'fasi');save(control,'storico')
if __name__=='__main__':run()
