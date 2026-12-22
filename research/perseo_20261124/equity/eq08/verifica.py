"""Seconda verifica con punteggi interi e cronologia degli eseguiti."""
from misure import *
def H(series):
    return max([0]+[z for x,y,z in zip(series,series[1:],series[2:]) if z>y and z-2*y+x>=16 and z>=40])/80
def run():
    old=pd.read_csv(out/'prima_non_valida.csv')
    s=pd.read_csv(out/'sintesi.csv')
    np.testing.assert_array_equal(s.query("area in ['AZ','USA']").values,old.query("area in ['AZ','USA']").values)
    rows=[]
    for area in areas:
        plans=dict(np.load(tmp/(area+'_piani.npz')))
        data=dict(np.load(tmp/(area+'_eseguiti.npz')))
        picks,w=plans['picks'],plans['weights']
        lengths,events=data['lengths'],data['fills']
        M,R,N,_=picks.shape
        assert M==7 and N==34 and lengths.sum()==len(events)
        if area!='AZ':
            base=dict(np.load(tmp/(area+'_input.npz')))
            obs=base['observed']
            np.testing.assert_array_equal(picks[0],base['pairs'])
        else:
            base=dict(np.load(tmp/'base.npz'))
            np.testing.assert_array_equal(picks[0],base['pairs'])
            prior=np.load('tmp07/simulazioni.npz')
            assert np.array_equal(data['nav'][0],prior['nav'][0][...,prior['m']])
            assert np.array_equal(events[:lengths[:84].sum()],prior['fills'][:lengths[:84].sum()])
        tape=plans['tape']
        limits=np.r_[0,np.cumsum(plans['lengths'])]
        for t in range(N):
            stack=np.rint(tape[limits[t]:limits[t+1]]*20).astype(int)
            assert np.allclose(stack/20,tape[limits[t]:limits[t+1]])
            for r in range(R):
                a,b=picks[0,r,t]
                assert base['masks' if area!='AZ' else 'mask'][r,picks[:,r,t]].all()
                x,y=stack[:,a,:],stack[:,b,:]
                ma=x[:,2]*4;cl=(x[:,1]+y[:,1])*2
                cut=H((cl+ma)//2)
                amt=1-.75*cut
                amax=(1-.75*H(ma))*(1-.375*H(cl))
                first=.5+.25*(H(y[:,0]*4)-H(x[:,0]*4))
                weights=np.array([[amt/2]*2,[amax/2]*2,[amt*first,amt*(1-first)]]+[[amt/2]*2]*3+[[.5,.5]])
                assert np.max(abs(weights-w[:,r,t]))<1e-10
                for i in [3,4,5]:
                    mask=picks[i,r,t]!=[a,b]
                    assert mask.sum()<=1
                    if mask.any():
                        h=picks[i,r,t][mask][0]
                        assert h in plans['reserves'][t*R+r,4:]
        ofs=0;deferred=0;maxdelay=0
        for seq,(i,j,r) in enumerate(np.ndindex(7,4,R)):
            f=events[ofs:ofs+lengths[seq]];ofs+=lengths[seq]
            d=np.unique(f['day']);days=plans['plans']+list(scenarios.values())[j][1]
            assert len(d)==len(days) and np.all(d>=days)
            if area!='AZ':
                assert obs[f['day'],f['id']].all()
                for t in np.flatnonzero(d>days):
                    ids=picks[i,r,max(t-1,0):t+1].ravel()
                    assert not obs[days[t]:d[t],ids].all(axis=1).any()
                    deferred+=1
                maxdelay=max(maxdelay,max(d-days))
        assert ofs==len(events)
        rows.append(dict(area=area,checked_weights=M*R*N,checked_orders=ofs,delays=deferred,longest_extra_delay=maxdelay,
                         unaltered_USA=area in ('USA','AZ'),n_accounts=len(lengths)))
    save(rows,'verifiche')
    print(pd.DataFrame(rows))
if __name__=='__main__':run()
