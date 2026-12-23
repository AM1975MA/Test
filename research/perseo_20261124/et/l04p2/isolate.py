"""Fissa le sedici regole supplementari senza aprire gli esiti."""
import numpy as np,subprocess
subprocess.run("sha256sum --quiet -c p2/locked.sha256".split(),check=True)
def patterns(Z,D):
    k=Z[:,:,1:].mean(2);lead=Z[:,:,3:].mean(2);peer=Z[:,:,2]
    a=k[:,:4].mean(1);b=k[:,4:].mean(1)
    r=lead[:,4:6].mean(1);s=lead[:,6:].mean(1)
    c=peer[:,4:6].mean(1);d=peer[:,6:].mean(1)
    out=np.stack([(a>=0)&(b>=0),(a>=0)&(b<0),(a<0)&(b>=0),(a<0)&(b<0),
        (r<0)&(c>=0)&(d<0),(r<0)&(c>=0)&(d>=0),(D<-.15)&(b<0),(s<0)&(d>=0)])
    assert (out[:4].sum(0)==1).all()
    return out

for m in ['TR','USA','EU']:
    q=np.load('privP/'+m+'_data.npz');a=np.load('privP2/'+m+'.npz')
    offset=int(q['ptr'][21]);sign=a['orient']
    J=patterns(a['seq'][offset:]*sign[:,None,None],a['shift'][offset:]).T&a['active'][:,None]
    S=a['calls'][:,0,None]
    z=np.column_stack([S,np.where(J,-sign[:,None],S),np.where(J,sign[:,None],S)])
    names=['S']+[k+str(j) for k in ['A','V'] for j in range(1,9)]
    assert np.all(abs(z)==1) and np.array_equal(J[:,:4].sum(1),a['active'])
    np.savez_compressed('privP2/'+m+'_solo.npz',calls=z,events=J,labels=names)
    print(m,len(z))
