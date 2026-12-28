from regole33 import *
primari=nomi
extra='A_STOP A_PESO V_PESO V_ENTRAMBI CONCORDE UNIONE C_MERCATO U_MERCATO A_MERCATO V_ME'.split()
nomi=primari+extra
confronti=confronti+[(k,b) for k in extra for b in ['BP','TEMPI']]+[('V_ENTRAMBI','STOP_STRETTO'),('V_ENTRAMBI','V_PESO'),('AMPIEZZA','A_PESO'),('AMPIEZZA','A_STOP'),('V_ME','ME_SINGOLA')]+[(k,b) for k in ['C_MERCATO','U_MERCATO','A_MERCATO'] for b in ['MERCATO','ST_MERCATO']]
assert len(confronti)==len(set(confronti))
def aggiunte(z,d,fer,state,dist,end,a):
    book,_=fisso(z,d,fer,state,dist,end,a)
    h=a['ix'].searchsorted(np.arange(end),'right')-1
    A=book['AMPIEZZA'][6][:-1]<1
    V=book['STOP_STRETTO'][6][:-1]<1
    mix=a['mix'][h]
    out={}
    def add(k,trigger,wt=None,src='TEMPI'):
        plan=list(book[src]);w=plan[1].copy();mm=plan[6].copy()
        if wt is not None:w[:-1]*=np.where(wt&(mix<np.log(1.0035)),np.where(mix<0,.5,.75),1.)
        if trigger is not None:mm[:-1]*=1.-.15*trigger
        plan[1]=w;plan[6]=mm
        out[k]=tuple(plan)
    add('A_STOP',A);add('A_PESO',None,A);add('V_PESO',None,V);add('V_ENTRAMBI',V,V)
    add('CONCORDE',V&A);add('UNIONE',V|A)
    add('C_MERCATO',V&A,src='MERCATO');add('U_MERCATO',V|A,src='MERCATO')
    add('A_MERCATO',A,src='MERCATO');add('V_ME',V,src='ME_SINGOLA')
    np.testing.assert_array_equal(out['A_PESO'][1],book['AMPIEZZA'][1])
    np.testing.assert_array_equal(out['A_STOP'][6],book['AMPIEZZA'][6])
    return out
def load(g,m):
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        u={k:ar[k] for k in ar.files if not k.startswith('f') or k=='f0'}
    with np.load(q/f'b_{g}_{m}.npz') as ar:
        for k in ['v'+str(j) for j in range(7)]+['stat','pesi','stop']:
            u[k]=np.concatenate([u[k],ar[k]])
        u['r0']=np.r_[u['r0'],ar['r0']+len(u['bounds0'])-1]
        u['bounds0']=np.r_[u['bounds0'],ar['bounds0'][1:]+len(u['f0'])]
        u['f0']=np.concatenate([u['f0'],ar['f0']])
    return u
