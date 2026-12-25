from selettore import *
from multiprocessing import get_context
def check(cut):
    # Le due repliche sono indipendenti dalla memoria del calcolo completo.
    audits=[]
    d=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates'])
    vals=np.load(R/'piani.npz')
    df=pd.read_csv(R/'prefissi.csv');fl=pd.read_csv(R/'fold.csv')
    for extreme in [False,True]:
        plans,h,l,g,s,bs,ids=generate(cut,extreme)
        logs=fl[fl.piano<=cut];acc=0
        assert np.array_equal(h.reshape(-1,5)[:,-1],df.sha256[df.piano<=cut])
        assert len(logs)==len(l)
        if bs:np.testing.assert_array_equal(bs,vals['beta'][:len(bs)])
        assert np.array_equal(np.array(l,object).reshape(-1,13)[:,6],logs.scelta.values)
        for key in plans:
            val=vals[key]
            val=val[d[val[:,1]]<=cut]
            for i,num in enumerate(ids):
                a=val[val[:,0]==num,1:]
                np.testing.assert_array_equal(a,np.asarray(plans[key][i],int).reshape(-1,5));acc+=len(a)
        audits.append([cut,extreme,len(h),len(bs),len(logs),acc])
    return audits
if __name__=='__main__':
    d=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates'])
    cuts=sorted(['2020-01-03','2026-10-16','2024-06-14','2025-06-30']+[str(t.date()) for t in d[~d.to_period('Y').duplicated()]])
    with get_context('fork').Pool(3) as pool:out=pool.map(check,cuts)
    pd.DataFrame(sum(out,[]),columns='taglio estremo snapshot fit piani decisioni'.split()).to_csv(R/'audit.csv',index=False)
    print(out)
