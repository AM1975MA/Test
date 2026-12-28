"""Codifica senza perdita dei percorsi e delle righe di ordine ripetute."""
from comune import *
def pack(pair):
    g,m=pair
    f=Q/f'run_{g}_{m}.npz'
    if not f.exists() and (Q/f'pack_{g}_{m}.npz').exists():return
    with np.load(f) as ar:x=dict(ar)
    data=x.copy();keys=['grid','operativi','stress','pert']
    mat=np.vstack([data.pop(k) for k in keys])
    v,ids=np.unique(mat,axis=0,return_inverse=True)
    data['saldi']=v
    for k,j in zip(keys,np.split(ids.ravel(),np.cumsum([len(x[k]) for k in keys])[:-1])):
        data['ix_'+k]=j.astype(np.uint16)
    data['elenco'],inv=np.unique(data.pop('orders'),return_inverse=True)
    data['riga']=inv.astype(np.uint32)
    np.savez_compressed(Q/f'pack_{g}_{m}.npz',**data)
    y=leggi(g,m);assert y.keys()==x.keys()
    for k in y:assert y[k].shape==x[k].shape and y[k].dtype==x[k].dtype and y[k].tobytes()==x[k].tobytes()
    f.unlink()
    print(g,m,len(v),flush=True)
if __name__=='__main__':
    todo=[(g,m) for g,m in U if (Q/f'attr_{g}_{m}.csv').exists()]
    if 'parziale' not in sys.argv:assert len(todo)==93
    parallel(pack,todo)
