from comune import *
from nucleo import *
def verifyone(job):
    m,g=job
    with arc(40) as z,arc(39) as a:
        u=get(z,job);pr=get(z,job,'pred');src=get(a,job,'dati');prior=get(a,job,'pred')
        base=get(a,job,fields=['nomi','v','dates','mo'])
        e=pd.read_csv(io.BytesIO(z.read(f'W40/privato/esiti_{g}_{m}.csv')))
        e=e[e.scenario=='cap_rit']
    v=u['v'];days=pd.DatetimeIndex(u['dates']);mo=u['mo'];ix=u['ix'];t=u['nomi'].tolist()
    assert len(mo)==83 and len(v)==61 and len(ix)==len(src['ix'])
    assert days[mo].to_period("M").equals(pd.period_range('2020-01','2026-11',freq='M'))
    assert np.array_equal(days.values,base['dates']) and np.array_equal(mo,base['mo']) and np.array_equal(v[0],base['v'][list(base['nomi']).index('BP')])
    assert (v[:,0]==10000).all() and (v>0).all() and t==e.metodo.tolist()
    compare(metric(v,days),e[['CAGR','maxDD','Calmar','Sortino']].values)
    for r in (src,pr,prior):
        for k in ('ix','mo'):np.testing.assert_equal(r[k],u[k])
    assert t==list(fixed)+adaptive
    for code in ('fit','cal'):
        assert np.all(pr[code][:,1]-pr[code][:,2]>=5)
    cache={};nn=0;min_gap=999
    for j in range(8):
        pesi=src['pesi'][j];y=src['y'][j]
        ok=(pesi>0)&src['use'];train=ok&~src['held'][j]
        X=Xdata(src['X'],src['Z'],pesi)
        key=(sig(pesi),sig(train),sig(y[train]))
        if key not in cache:cache[key]=verificata(X,ok,train,ix,mo,y)
        raw,adj,err,age,pen,l,log=cache[key]
        for x,y0 in ((raw,prior['fore'][j,0]),(pen,prior['scelte'][j,0]),(age,pr['age'][j]),(np.array([raw,adj,err]),pr['v'][j])):
            np.testing.assert_equal(x,y0)
        nn+=len(l)+len(log)
        min_gap=min(min_gap,*[(ll[:,0]-ll[:,1]).min() for ll in (l,log)])
    scores=u['score'];assert scores.shape==(82,393)
    assert np.all(scores[:25]==0) and (u['last'][:25]==-1).all()
    assert np.array_equal(u['last'][25:],mo[24:-2]) and min(mo[25:-1]-u['last'][25:])>=18
    check=np.vstack([src['nav'],v[:18]])
    ids=list(range(8))+list(fixed.values())
    for i in range(25,82):
        sl=slice(mo[max(0,i-37)],mo[i-1]+1)
        compare(score(check[:,sl],days[sl]),scores[i,ids])
    sel={k:sub[scores[:,sub].argmax(1)] for k,sub in arms.items()}
    for k,tr in trans.items():sel[k]=tr[sel[k[:-1]+'0']]
    pick=np.array([sel[k] for k in adaptive])
    np.testing.assert_equal(pick,u['scelte'])
    # Position before any order bearing the same date, including splits by broker quantity.
    f=u['ordini'];lim=u['lim'];keep=u['keep'];assert keep[f['id']].all()
    assert (f['day']<mo[-1]).all() and (f['qty']==np.round(f['qty'])).all()
    assert keep[src['alt'][src['alt']>=0]].all()
    opts=options(pr['v'])
    newsel=np.vstack([np.full((1,82),k) for k in fixed.values()]+[pick])
    op=opts[newsel[:,np.searchsorted(mo,ix,'right')-1],np.arange(len(ix))]
    assert np.array_equal(op[np.arange(len(t))[:,None],np.arange(len(ix)),u['stati']],u['azioni'])
    for j,line in enumerate(e.itertuples()):
        ff=f[lim[j]:lim[j+1]]
        assert hashlib.sha256(v[j].tobytes()+ff.tobytes()).hexdigest()==line.impronta
        compare(ff['fee'].sum(),line.costi)
        before=np.zeros((len(ix),2),int)
        for k in range(2):
            targ=src['ids'][:,k]
            for id0 in np.unique(targ):
                z=targ==id0;sub=ff[ff['id']==id0]
                before[z,k]=np.r_[0,sub['qty'].cumsum()][sub['day'].searchsorted(ix[z])]>0
        np.testing.assert_array_equal(before[:,0]+2*before[:,1],u['stati'][j])
    return [m,g,len(v),len(f),len(t)*len(ix),len(cache),nn,min_gap,len(pick)*82,57*len(ids),min(mo[25:-1]-u['last'][25:]),len(keep),keep.sum()]
if __name__=='__main__':
    for n in (39,40):verify(n)
    if len(sys.argv)>1:print(verifyone(pairs[0]))
    else:save(par(verifyone),'verifica','area gruppo conti ordini stati stime_distinte fit_cal distacco_min scelte punteggi filtro_min universo candidati')
