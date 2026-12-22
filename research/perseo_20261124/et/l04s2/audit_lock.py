"""Verifica indipendente prima degli esiti. Esegue da radice, dopo audit_input.py e lock.py."""
from audit_input import arr, ZipFile, np, pd, glob
from hashlib import file_digest

def verify(m):
    locked=np.load(f'priv2/{m}.npz')
    names=locked['names']
    x=pd.DataFrame(locked['X'],columns=locked['fields'])
    bits=locked['bits']
    tr=pd.read_csv(f'et172/train_{m}.csv',usecols=['k','date','N','L','j']).query('k==20')
    np.testing.assert_array_equal(tr.date,locked['dates'])
    assert len(x)==tr.N.sum() and len(tr)==34
    idx=np.concatenate([np.arange(start,start+n) for start,n in
                        zip((tr.L*tr.N).cumsum()-tr.L*tr.N,tr.N)])
    np.testing.assert_array_equal(idx,x['index'])
    sig=np.load(f'et172/{m}20.npy',mmap_mode='r')
    np.testing.assert_array_equal(sig[idx,2],x.id)
    np.testing.assert_array_equal(sig[idx,4],x.vol)
    np.testing.assert_array_equal(sig[idx,11],x.R)
    np.testing.assert_array_equal(np.load(f'final/pred{m}20.npy',mmap_mode='r')[idx,9],x.B)
    universe=arr(z,'tmp201/riduzione_'+m+'.npz')
    rk=universe['rankings']
    c=arr(z,'tmp201/coppie_'+m+'_0.npz')
    renewals=pd.DatetimeIndex(arr(z,'tmp201/D2_'+m+'.npz')['dates'])[c['ix']]
    pairs=c['D'][:91,renewals.get_indexer(pd.to_datetime(tr.date)),:2].astype(int)
    masks=universe['mask'][:91]
    gi={k:1<<i for i,k in enumerate(locked['groups'])}
    assert len(gi)==24 and bits.shape==(91,len(x))
    for j,t in enumerate(tr.itertuples()):
        sel=x.month==j
        u=x[sel]
        ids=u.id.to_numpy(dtype=int)
        symbols=names[ids]
        d=ref.loc[(m,t.date)].loc[symbols]
        g=fc.loc[(m,t.date)].loc[symbols]
        np.testing.assert_array_equal(pd.factorize(g.family_id)[0],u.family)
        np.testing.assert_array_equal(g.position,u.pos)
        np.testing.assert_array_equal(rk[j,ids],u.orig)
        np.testing.assert_allclose(d[['A0','A2']],u[['A0','A2']],rtol=0,atol=1.e-13)
        assert np.all((u[['A0','A2','B']]>=0)&(u[['A0','A2','B']]<=1))
        assert np.all(sig[idx[sel],0]==t.j) and np.unique(sig[idx[sel],1]).size==1
        assert np.array_equal(symbols,np.sort(symbols))
        order=np.argsort(rk[j]);order=order[rk[j,order]>=0]
        rep=g.rep.to_numpy()
        us=g.u109.to_numpy()
        pos=u.pos.to_numpy()
        orig=u.orig.to_numpy()
        R=u.R.to_numpy()
        vol=u.vol.to_numpy()
        factors=dict(A2=-d.A2.to_numpy(),A0=-d.A0.to_numpy(),O=orig,B=-u.B.to_numpy(),V=-vol)
        actual=bits[:,sel]
        for b in range(91):
            valid=masks[b,j,ids]
            common=np.flatnonzero(valid & (orig>=0))
            expected=np.zeros(len(u),dtype=np.uint32)
            def put(k,i):
                expected[i]|=gi[k]
            put('cat',valid)
            put('common',common)
            n=len(common)
            def sort(v,i=common):
                return i[np.lexsort((i,v[i]))]
            # L'ordine di ingresso è alfabetico per simbolo.
            o=sort(orig)
            a=sort(factors['A2'])
            h=(n+1)//2
            top=np.zeros(len(u),bool);top[o[:h]]=True
            hi=np.zeros(len(u),bool);hi[a[:h]]=True
            for k,cond in dict(HH=hi&top,HL=hi&~top,LH=~hi&top,LL=~hi&~top).items():
                put(k,common[cond[common]])
            combo=np.zeros(len(u))
            combo[o]=np.arange(n)
            combo[a]+=np.arange(n)
            for k,v in dict(**factors,AO=combo).items():
                seq=sort(v)
                put(k+'_10',seq[:10]);put(k+'_dec',seq[:int(np.ceil(n*.1))])
            put('R10',sort(-R,o[:20])[:10])
            put('RV10',sort(-R/vol,o[:20])[:10])
            put('O_pre',np.isin(ids,order[masks[b,j,order]][:10]))
            put('rep10',sort(pos,np.flatnonzero(valid & rep))[:10])
            put('U109',valid&us)
            put('F7',np.isin(ids,pairs[b,j]))
            if not np.array_equal(expected,actual[b]):
                error=np.bitwise_or.reduce(expected^actual[b])
                raise AssertionError((m,t.date,b,[k for k in gi if gi[k]&error]))
    print(m,len(x),'chiavi e stime verificate, 24 gruppi × 34 rinnovi × 91 universi identici')

if __name__=='__main__':
    with ZipFile('inputs2/ETF/Perseo_ET179.zip') as src, src.open('private/ETF/Perseo_ET174.zip') as et, open('inputs2/et174.zip','rb') as raw:
        assert file_digest(et,'sha256').digest()==file_digest(raw,'sha256').digest()
    with ZipFile('inputs2/et174.zip') as previous:
        ref=pd.read_csv(previous.open('et174/forecasts.csv.gz'),compression='gzip',
            usecols='market date ticker A0 A2'.split(),float_precision='round_trip').set_index(['market','date','ticker']).sort_index()
    fc=pd.concat([pd.read_csv(x,usecols='market date ticker position u109 rep family_id'.split())
                  for x in sorted(glob('et119/out/forecast_*.csv.gz'))]).set_index(['market','date','ticker']).sort_index()
    with ZipFile('inputs2/ETF/Perseo_ET201.zip') as z:
        for m in ['TR','EU','USA']:
            verify(m)
