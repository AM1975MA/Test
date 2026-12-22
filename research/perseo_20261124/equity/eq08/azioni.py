from regole import *
sys.path.insert(0,'eq07')
import strategie as base
def source():
    z=np.load('tmp04/input.npz')
    b=np.load(tmp/'base.npz')
    for j,u in enumerate(base.test):
        k=base.ix[u]
        valid=np.flatnonzero(z['when'][:,0]==u)
        stamps=np.r_[z['when'][valid,1],k-1]
        tape=levels[np.concatenate([z['phase'][valid],z['P'][u][None]])]
        np.testing.assert_array_equal(levels,base.levels)
        assert (b['cid'][j]>=0).all()
        yield k,stamps,tape,b['cid'][j],b['rank'][j],np.ones(len(base.names),bool),dict(origin=base.dates[k],last_rank=base.dates[k-1],neutral=0)
if __name__=='__main__':
    b=np.load(tmp/'base.npz')
    process('AZ',base.dates,base.names,b['mask'],np.arange(len(base.names)),b['pairs'],source())
    r=np.load(tmp/'AZ_piani.npz');old=np.load('tmp07/target.npz')
    np.testing.assert_array_equal(r['picks'][0],old['pairs'])
    np.testing.assert_array_equal(r['weights'][0],old['weights'][0])
    print('D3 identica')
